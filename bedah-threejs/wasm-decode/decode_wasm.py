#!/usr/bin/env python3
"""Decoder WASM -> WAT tulisan sendiri (tanpa tool eksternal).

Mem-parse modul WebAssembly: header, semua section, type, import, function,
table, memory, global, export, element, code (disassembly opcode MVP +
sign-extension + multi-value + bulk-memory + reference-types + SIMD +
atomics dasar), data (ringkas), custom (termasuk name section bila ada).
Opcode tak dikenal dicatat apa adanya dengan offset; disassembly fungsi
itu berhenti di titik tersebut (tidak mengarang).
"""
import struct
import sys
from pathlib import Path

VALTYPES = {0x7F: 'i32', 0x7E: 'i64', 0x7D: 'f32', 0x7C: 'f64',
            0x7B: 'v128', 0x70: 'funcref', 0x6F: 'externref'}
SECTIONS = {0: 'custom', 1: 'type', 2: 'import', 3: 'function', 4: 'table',
            5: 'memory', 6: 'global', 7: 'export', 8: 'start', 9: 'element',
            10: 'code', 11: 'data', 12: 'datacount', 13: 'tag'}
KINDS = {0: 'func', 1: 'table', 2: 'memory', 3: 'global', 4: 'tag'}

# Nama opcode satu byte (MVP + sign-extension + reference-types).
OPS = {
    0x00: 'unreachable', 0x01: 'nop', 0x02: 'block', 0x03: 'loop',
    0x04: 'if', 0x05: 'else', 0x0B: 'end', 0x0C: 'br', 0x0D: 'br_if',
    0x0E: 'br_table', 0x0F: 'return', 0x10: 'call', 0x11: 'call_indirect',
    0x1A: 'drop', 0x1B: 'select', 0x1C: 'select',
    0x20: 'local.get', 0x21: 'local.set', 0x22: 'local.tee',
    0x23: 'global.get', 0x24: 'global.set',
    0x25: 'table.get', 0x26: 'table.set',
    0x28: 'i32.load', 0x29: 'i64.load', 0x2A: 'f32.load', 0x2B: 'f64.load',
    0x2C: 'i32.load8_s', 0x2D: 'i32.load8_u', 0x2E: 'i32.load16_s',
    0x2F: 'i32.load16_u', 0x30: 'i64.load8_s', 0x31: 'i64.load8_u',
    0x32: 'i64.load16_s', 0x33: 'i64.load16_u', 0x34: 'i64.load32_s',
    0x35: 'i64.load32_u', 0x36: 'i32.store', 0x37: 'i64.store',
    0x38: 'f32.store', 0x39: 'f64.store', 0x3A: 'i32.store8',
    0x3B: 'i32.store16', 0x3C: 'i64.store8', 0x3D: 'i64.store16',
    0x3E: 'i64.store32', 0x3F: 'memory.size', 0x40: 'memory.grow',
    0x41: 'i32.const', 0x42: 'i64.const', 0x43: 'f32.const', 0x44: 'f64.const',
    0x45: 'i32.eqz', 0x46: 'i32.eq', 0x47: 'i32.ne', 0x48: 'i32.lt_s',
    0x49: 'i32.lt_u', 0x4A: 'i32.gt_s', 0x4B: 'i32.gt_u', 0x4C: 'i32.le_s',
    0x4D: 'i32.le_u', 0x4E: 'i32.ge_s', 0x4F: 'i32.ge_u',
    0x50: 'i64.eqz', 0x51: 'i64.eq', 0x52: 'i64.ne', 0x53: 'i64.lt_s',
    0x54: 'i64.lt_u', 0x55: 'i64.gt_s', 0x56: 'i64.gt_u', 0x57: 'i64.le_s',
    0x58: 'i64.le_u', 0x59: 'i64.ge_s', 0x5A: 'i64.ge_u',
    0x5B: 'f32.eq', 0x5C: 'f32.ne', 0x5D: 'f32.lt', 0x5E: 'f32.gt',
    0x5F: 'f32.le', 0x60: 'f32.ge', 0x61: 'f64.eq', 0x62: 'f64.ne',
    0x63: 'f64.lt', 0x64: 'f64.gt', 0x65: 'f64.le', 0x66: 'f64.ge',
    0x67: 'i32.clz', 0x68: 'i32.ctz', 0x69: 'i32.popcnt', 0x6A: 'i32.add',
    0x6B: 'i32.sub', 0x6C: 'i32.mul', 0x6D: 'i32.div_s', 0x6E: 'i32.div_u',
    0x6F: 'i32.rem_s', 0x70: 'i32.rem_u', 0x71: 'i32.and', 0x72: 'i32.or',
    0x73: 'i32.xor', 0x74: 'i32.shl', 0x75: 'i32.shr_s', 0x76: 'i32.shr_u',
    0x77: 'i32.rotl', 0x78: 'i32.rotr',
    0x79: 'i64.clz', 0x7A: 'i64.ctz', 0x7B: 'i64.popcnt', 0x7C: 'i64.add',
    0x7D: 'i64.sub', 0x7E: 'i64.mul', 0x7F: 'i64.div_s', 0x80: 'i64.div_u',
    0x81: 'i64.rem_s', 0x82: 'i64.rem_u', 0x83: 'i64.and', 0x84: 'i64.or',
    0x85: 'i64.xor', 0x86: 'i64.shl', 0x87: 'i64.shr_s', 0x88: 'i64.shr_u',
    0x89: 'i64.rotl', 0x8A: 'i64.rotr',
    0x8B: 'f32.abs', 0x8C: 'f32.neg', 0x8D: 'f32.ceil', 0x8E: 'f32.floor',
    0x8F: 'f32.trunc', 0x90: 'f32.nearest', 0x91: 'f32.sqrt', 0x92: 'f32.add',
    0x93: 'f32.sub', 0x94: 'f32.mul', 0x95: 'f32.div', 0x96: 'f32.min',
    0x97: 'f32.max', 0x98: 'f32.copysign',
    0x99: 'f64.abs', 0x9A: 'f64.neg', 0x9B: 'f64.ceil', 0x9C: 'f64.floor',
    0x9D: 'f64.trunc', 0x9E: 'f64.nearest', 0x9F: 'f64.sqrt', 0xA0: 'f64.add',
    0xA1: 'f64.sub', 0xA2: 'f64.mul', 0xA3: 'f64.div', 0xA4: 'f64.min',
    0xA5: 'f64.max', 0xA6: 'f64.copysign',
    0xA7: 'i32.wrap_i64', 0xA8: 'i32.trunc_f32_s', 0xA9: 'i32.trunc_f32_u',
    0xAA: 'i32.trunc_f64_s', 0xAB: 'i32.trunc_f64_u', 0xAC: 'i64.extend_i32_s',
    0xAD: 'i64.extend_i32_u', 0xAE: 'i64.trunc_f32_s', 0xAF: 'i64.trunc_f32_u',
    0xB0: 'i64.trunc_f64_s', 0xB1: 'i64.trunc_f64_u', 0xB2: 'f32.convert_i32_s',
    0xB3: 'f32.convert_i32_u', 0xB4: 'f32.convert_i64_s',
    0xB5: 'f32.convert_i64_u', 0xB6: 'f32.demote_f64', 0xB7: 'f64.convert_i32_s',
    0xB8: 'f64.convert_i32_u', 0xB9: 'f64.convert_i64_s',
    0xBA: 'f64.convert_i64_u', 0xBB: 'f64.promote_f32',
    0xBC: 'i32.reinterpret_f32', 0xBD: 'i64.reinterpret_f64',
    0xBE: 'f32.reinterpret_i32', 0xBF: 'f64.reinterpret_i64',
    0xC0: 'i32.extend8_s', 0xC1: 'i32.extend16_s', 0xC2: 'i64.extend8_s',
    0xC3: 'i64.extend16_s', 0xC4: 'i64.extend32_s',
    0xD0: 'ref.null', 0xD1: 'ref.is_null', 0xD2: 'ref.func',
}
# Prefix 0xFC: saturating truncation + bulk memory + table ops.
FC_OPS = {0: 'i32.trunc_sat_f32_s', 1: 'i32.trunc_sat_f32_u',
          2: 'i32.trunc_sat_f64_s', 3: 'i32.trunc_sat_f64_u',
          4: 'i64.trunc_sat_f32_s', 5: 'i64.trunc_sat_f32_u',
          6: 'i64.trunc_sat_f64_s', 7: 'i64.trunc_sat_f64_u',
          8: 'memory.init', 9: 'data.drop', 10: 'memory.copy',
          11: 'memory.fill', 12: 'table.init', 13: 'elem.drop',
          14: 'table.copy', 15: 'table.grow', 16: 'table.size',
          17: 'table.fill'}
# Prefix 0xFD: SIMD. Nama untuk sub-opcode yang dikenal; sisanya
# ditulis sebagai simd.<n> (operand tetap diparse sesuai aturan di bawah).
FD_OPS = {
    0: 'v128.load', 1: 'v128.load8x8_s', 2: 'v128.load8x8_u',
    3: 'v128.load16x4_s', 4: 'v128.load16x4_u', 5: 'v128.load32x2_s',
    6: 'v128.load32x2_u', 7: 'v128.load8_splat', 8: 'v128.load16_splat',
    9: 'v128.load32_splat', 10: 'v128.load64_splat', 11: 'v128.store',
    12: 'v128.const', 13: 'i8x16.shuffle', 14: 'i8x16.swizzle',
    15: 'i8x16.splat', 16: 'i16x8.splat', 17: 'i32x4.splat',
    18: 'i64x2.splat', 19: 'f32x4.splat', 20: 'f64x2.splat',
    21: 'i8x16.extract_lane_s', 22: 'i8x16.extract_lane_u',
    23: 'i8x16.replace_lane', 24: 'i16x8.extract_lane_s',
    25: 'i16x8.extract_lane_u', 26: 'i16x8.replace_lane',
    27: 'i32x4.extract_lane', 28: 'i32x4.replace_lane',
    29: 'i64x2.extract_lane', 30: 'i64x2.replace_lane',
    31: 'f32x4.extract_lane', 32: 'f32x4.replace_lane',
    33: 'f64x2.extract_lane', 34: 'f64x2.replace_lane',
    84: 'v128.load8_lane', 85: 'v128.load16_lane', 86: 'v128.load32_lane',
    87: 'v128.load64_lane', 88: 'v128.store8_lane', 89: 'v128.store16_lane',
    90: 'v128.store32_lane', 91: 'v128.store64_lane',
    92: 'v128.load32_zero', 93: 'v128.load64_zero',
    94: 'f32x4.demote_f64x2_zero', 95: 'f64x2.promote_low_f32x4',
}
# Prefix 0xFE: atomics (nama dasar; operand memarg kecuali fence).
FE_OPS = {0: 'memory.atomic.notify', 1: 'memory.atomic.wait32',
          2: 'memory.atomic.wait64', 3: 'atomic.fence'}


class Reader:
    def __init__(self, data, pos=0, end=None):
        self.d = data
        self.i = pos
        self.end = len(data) if end is None else end

    def byte(self):
        b = self.d[self.i]
        self.i += 1
        return b

    def bytes(self, n):
        b = self.d[self.i:self.i + n]
        self.i += n
        return b

    def uleb(self):
        r = s = 0
        while True:
            b = self.byte()
            r |= (b & 0x7F) << s
            if not b & 0x80:
                return r
            s += 7

    def sleb(self, bits=64):
        r = s = 0
        while True:
            b = self.byte()
            r |= (b & 0x7F) << s
            s += 7
            if not b & 0x80:
                if b & 0x40:
                    r -= 1 << s
                return r

    def name(self):
        n = self.uleb()
        return self.bytes(n).decode('utf-8', 'replace')

    def valtype(self):
        b = self.byte()
        return VALTYPES.get(b, f'valtype_0x{b:02x}')

    def limits(self):
        flag = self.uleb()
        lo = self.uleb()
        hi = self.uleb() if flag & 1 else None
        shared = bool(flag & 2)
        mem64 = bool(flag & 4)
        return lo, hi, shared, mem64


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


class Module:
    def __init__(self, data):
        self.d = data
        self.types = []        # (params, results)
        self.imports = []      # (module, name, kind, desc)
        self.func_types = []   # typeidx per fungsi terdefinisi
        self.tables = []
        self.memories = []
        self.globals = []      # (valtype, mut, init_expr_text)
        self.exports = []      # (name, kind, index)
        self.start = None
        self.elements = []
        self.codes = []        # (locals, body_start, body_end)
        self.datas = []        # (kind, memidx, offset_expr, size)
        self.customs = []      # (name, size)
        self.func_names = {}
        self.datacount = None
        self.sections_seen = []
        self.unknown_opcodes = {}  # opcode -> count


def parse_init_expr(r):
    """Baca ekspresi inisialisasi sampai 0x0B; kembalikan teks ringkas."""
    parts = []
    depth = 0
    while True:
        op = r.byte()
        if op == 0x0B and depth == 0:
            break
        if op in (0x02, 0x03, 0x04):
            depth += 1
            r.sleb()
            parts.append(OPS[op])
        elif op == 0x0B:
            depth -= 1
            parts.append('end')
        elif op == 0x41:
            parts.append(f'i32.const {r.sleb()}')
        elif op == 0x42:
            parts.append(f'i64.const {r.sleb()}')
        elif op == 0x43:
            parts.append(f'f32.const {struct.unpack("<f", r.bytes(4))[0]}')
        elif op == 0x44:
            parts.append(f'f64.const {struct.unpack("<d", r.bytes(8))[0]}')
        elif op == 0x23:
            parts.append(f'global.get {r.uleb()}')
        elif op == 0xD0:
            parts.append(f'ref.null {r.sleb()}')
        elif op == 0xD2:
            parts.append(f'ref.func {r.uleb()}')
        elif op == 0xFD:
            sub = r.uleb()
            if sub == 12:
                parts.append('v128.const ' + r.bytes(16).hex())
            else:
                parts.append(f'simd.{sub}')
        else:
            parts.append(f'op_0x{op:02x}')
    return ' '.join(parts) if parts else '(kosong)'


def parse_name_section(m, r, end):
    while r.i < end:
        sub = r.uleb()
        size = r.uleb()
        sub_end = r.i + size
        if sub == 1:  # function names
            for _ in range(r.uleb()):
                idx = r.uleb()
                m.func_names[idx] = r.name()
        r.i = sub_end


def parse(m):
    d = m.d
    assert d[:4] == b'\x00asm', 'magic bukan WASM'
    version = struct.unpack('<I', d[4:8])[0]
    r = Reader(d, 8)
    while r.i < len(d):
        sid = r.byte()
        size = r.uleb()
        start = r.i
        end = start + size
        m.sections_seen.append((sid, size, start))
        if sid == 0:
            nm = r.name()
            m.customs.append((nm, size))
            if nm == 'name':
                parse_name_section(m, r, end)
        elif sid == 1:
            for _ in range(r.uleb()):
                form = r.byte()
                if form == 0x60:
                    params = [r.valtype() for _ in range(r.uleb())]
                    results = [r.valtype() for _ in range(r.uleb())]
                    m.types.append((params, results))
                else:
                    # Tipe GC/array/struct: catat apa adanya, lompat sisa
                    # entri tidak aman -> tandai dan berhenti di section ini.
                    m.types.append((['<form_0x%02x>' % form], []))
                    break
        elif sid == 2:
            for _ in range(r.uleb()):
                mod, nm, kind = r.name(), r.name(), r.byte()
                if kind == 0:
                    desc = f'(type {r.uleb()})'
                elif kind == 1:
                    et = r.valtype()
                    lo, hi, _, _ = r.limits()
                    desc = f'{lo} {hi if hi is not None else ""} {et}'
                elif kind == 2:
                    lo, hi, shared, mem64 = r.limits()
                    desc = f'{lo} {hi if hi is not None else ""}' + \
                           (' shared' if shared else '') + (' i64' if mem64 else '')
                elif kind == 3:
                    vt = r.valtype()
                    mut = 'mut' if r.byte() else ''
                    desc = f'({mut} {vt})' if mut else vt
                elif kind == 4:
                    r.byte()
                    desc = f'(type {r.uleb()})'
                else:
                    desc = f'<kind {kind}>'
                m.imports.append((mod, nm, KINDS.get(kind, str(kind)), desc))
        elif sid == 3:
            m.func_types = [r.uleb() for _ in range(r.uleb())]
        elif sid == 4:
            for _ in range(r.uleb()):
                et = r.valtype()
                lo, hi, _, _ = r.limits()
                m.tables.append((et, lo, hi))
        elif sid == 5:
            for _ in range(r.uleb()):
                m.memories.append(r.limits())
        elif sid == 6:
            for _ in range(r.uleb()):
                vt = r.valtype()
                mut = bool(r.byte())
                m.globals.append((vt, mut, parse_init_expr(r)))
        elif sid == 7:
            for _ in range(r.uleb()):
                nm, kind = r.name(), r.byte()
                m.exports.append((nm, KINDS.get(kind, str(kind)), r.uleb()))
        elif sid == 8:
            m.start = r.uleb()
        elif sid == 9:
            for _ in range(r.uleb()):
                flag = r.uleb()
                if flag == 0:
                    off = parse_init_expr(r)
                    idxs = [r.uleb() for _ in range(r.uleb())]
                    m.elements.append(f'aktif tabel 0 offset ({off}) func {idxs}')
                elif flag in (1, 2, 3):
                    if flag == 2:
                        r.uleb()
                        off = parse_init_expr(r)
                    else:
                        off = '-'
                    r.byte()  # elemkind
                    idxs = [r.uleb() for _ in range(r.uleb())]
                    m.elements.append(f'flag {flag} offset ({off}) func {idxs}')
                elif flag in (4, 5, 6, 7):
                    if flag in (5, 7):
                        pass
                    elif flag == 6:
                        r.uleb()
                        parse_init_expr(r)
                    else:
                        parse_init_expr(r)
                    if flag in (5, 6, 7):
                        r.valtype()
                    n = r.uleb()
                    for _ in range(n):
                        parse_init_expr(r)
                    m.elements.append(f'flag {flag} {n} ekspresi')
                else:
                    m.elements.append(f'flag {flag} <tidak dikenal>')
                    break
        elif sid == 10:
            for _ in range(r.uleb()):
                body_size = r.uleb()
                body_start = r.i
                locals_ = []
                for _ in range(r.uleb()):
                    cnt = r.uleb()
                    locals_.append((cnt, r.valtype()))
                m.codes.append((locals_, r.i, body_start + body_size))
                r.i = body_start + body_size
        elif sid == 11:
            for _ in range(r.uleb()):
                flag = r.uleb()
                if flag == 0:
                    off = parse_init_expr(r)
                    sz = r.uleb()
                    m.datas.append(('aktif', 0, off, sz, r.i))
                    r.i += sz
                elif flag == 1:
                    sz = r.uleb()
                    m.datas.append(('pasif', None, None, sz, r.i))
                    r.i += sz
                elif flag == 2:
                    mem = r.uleb()
                    off = parse_init_expr(r)
                    sz = r.uleb()
                    m.datas.append(('aktif', mem, off, sz, r.i))
                    r.i += sz
                else:
                    m.datas.append((f'flag {flag}', None, None, 0, r.i))
                    break
        elif sid == 12:
            m.datacount = r.uleb()
        r.i = end
    return version


def memarg(r):
    align = r.uleb()
    offset = r.uleb()
    s = ''
    if offset:
        s += f' offset={offset}'
    if align:
        s += f' align={1 << align}'
    return s


def blocktype(r):
    v = r.sleb()
    if v >= 0:
        return f' (type {v})'
    if v == -64:
        return ''
    return ' (result ' + VALTYPES.get(v & 0x7F, f'0x{v & 0x7F:02x}') + ')'


def disassemble(m, start, end):
    """Kembalikan (baris_teks, berhenti_karena_opcode_tak_dikenal)."""
    r = Reader(m.d, start, end)
    lines = []
    indent = 1
    unknown = None
    while r.i < end:
        off = r.i
        op = r.byte()
        if op == 0x0B:  # end
            indent = max(1, indent - 1)
            lines.append('  ' * indent + 'end')
            continue
        if op == 0x05:  # else
            lines.append('  ' * max(1, indent - 1) + 'else')
            continue
        name = OPS.get(op)
        operand = ''
        try:
            if op in (0x02, 0x03, 0x04):
                operand = blocktype(r)
            elif op in (0x0C, 0x0D, 0x10, 0x20, 0x21, 0x22, 0x23, 0x24,
                        0x25, 0x26, 0xD2):
                operand = f' {r.uleb()}'
            elif op == 0x0E:
                labels = [r.uleb() for _ in range(r.uleb())]
                operand = ' ' + ' '.join(map(str, labels + [r.uleb()]))
            elif op == 0x11:
                operand = f' (type {r.uleb()}) (table {r.uleb()})'
            elif op == 0x1C:
                operand = ' (result ' + ' '.join(
                    r.valtype() for _ in range(r.uleb())) + ')'
            elif 0x28 <= op <= 0x3E:
                operand = memarg(r)
            elif op in (0x3F, 0x40):
                r.byte()  # memidx cadangan
            elif op in (0x41, 0x42):
                operand = f' {r.sleb()}'
            elif op == 0x43:
                operand = f' {struct.unpack("<f", r.bytes(4))[0]!r}'
            elif op == 0x44:
                operand = f' {struct.unpack("<d", r.bytes(8))[0]!r}'
            elif op == 0xD0:
                operand = f' {r.sleb()}'
            elif op == 0xFC:
                sub = r.uleb()
                name = FC_OPS.get(sub, f'fc.{sub}')
                if sub == 8:
                    operand = f' {r.uleb()} (memory {r.byte()})'
                elif sub in (9, 13):
                    operand = f' {r.uleb()}'
                elif sub in (10,):
                    operand = f' (memory {r.byte()}) (memory {r.byte()})'
                elif sub == 11:
                    operand = f' (memory {r.byte()})'
                elif sub == 12:
                    operand = f' {r.uleb()} {r.uleb()}'
                elif sub == 14:
                    operand = f' {r.uleb()} {r.uleb()}'
                elif sub in (15, 16, 17):
                    operand = f' {r.uleb()}'
                elif sub > 17:
                    unknown = (f'0xFC {sub}', off)
            elif op == 0xFD:
                sub = r.uleb()
                name = FD_OPS.get(sub, f'simd.{sub}')
                if sub <= 11 or sub in (92, 93):
                    operand = memarg(r)
                elif sub == 12:
                    operand = ' i32x4 ' + ' '.join(
                        str(x) for x in struct.unpack('<4I', r.bytes(16)))
                elif sub == 13:
                    operand = ' ' + ' '.join(str(x) for x in r.bytes(16))
                elif 21 <= sub <= 34:
                    operand = f' {r.byte()}'
                elif 84 <= sub <= 91:
                    operand = memarg(r) + f' {r.byte()}'
            elif op == 0xFE:
                sub = r.uleb()
                name = FE_OPS.get(sub, f'atomic.{sub}')
                if sub == 3:
                    r.byte()
                else:
                    operand = memarg(r)
            elif op in (0xFB, 0xFF):
                sub = r.uleb()
                unknown = (f'0x{op:02X} {sub}', off)
                name = f'prefix_0x{op:02x}.{sub}'
            elif name is None:
                unknown = (f'0x{op:02X}', off)
                name = f'op_0x{op:02x}'
        except (IndexError, struct.error):
            unknown = (f'0x{op:02X} (operand terpotong)', off)
            name = name or f'op_0x{op:02x}'
        lines.append('  ' * indent + name + operand)
        if op in (0x02, 0x03, 0x04):
            indent += 1
        if unknown:
            m.unknown_opcodes[unknown[0]] = \
                m.unknown_opcodes.get(unknown[0], 0) + 1
            lines.append('  ' * indent +
                         f';; BERHENTI: opcode tak dikenal {unknown[0]} '
                         f'di offset {unknown[1]}')
            break
    return lines, unknown


def to_wat(m, version, src_name):
    out = [f';; WAT hasil decode sendiri dari {src_name}',
           f';; {len(m.d)} byte, versi WASM {version}',
           '(module']
    for sid, size, off in m.sections_seen:
        out.append(f'  ;; section {sid} ({SECTIONS.get(sid, "?")}) '
                   f'{size} byte @ offset {off}')
    for i, (params, results) in enumerate(m.types):
        p = f' (param {" ".join(params)})' if params else ''
        res = f' (result {" ".join(results)})' if results else ''
        out.append(f'  (type $t{i} (func{p}{res}))')
    imp_funcs = 0
    for mod, nm, kind, desc in m.imports:
        out.append(f'  (import "{esc(mod)}" "{esc(nm)}" ({kind} {desc}))')
        if kind == 'func':
            imp_funcs += 1
    for i, (et, lo, hi) in enumerate(m.tables):
        out.append(f'  (table $table{i} {lo} '
                   f'{hi if hi is not None else ""} {et})')
    for i, (lo, hi, shared, mem64) in enumerate(m.memories):
        out.append(f'  (memory $memory{i} {lo} '
                   f'{hi if hi is not None else ""}'
                   f'{" shared" if shared else ""}{" i64" if mem64 else ""})')
    for i, (vt, mut, init) in enumerate(m.globals):
        t = f'(mut {vt})' if mut else vt
        out.append(f'  (global $g{i} {t} ({init}))')
    for nm, kind, idx in m.exports:
        out.append(f'  (export "{esc(nm)}" ({kind} {idx}))')
    if m.start is not None:
        out.append(f'  (start {m.start})')
    for i, e in enumerate(m.elements):
        out.append(f'  ;; element {i}: {e}')
    for i, (kind, mem, off, sz, pos) in enumerate(m.datas):
        preview = m.d[pos:pos + 32]
        printable = ''.join(chr(c) if 32 <= c < 127 else '.'
                            for c in preview)
        out.append(f'  ;; data {i}: {kind} mem={mem} offset=({off}) '
                   f'{sz} byte, awalan: "{printable}"')
    stopped = 0
    for i, (locals_, start, end) in enumerate(m.codes):
        fidx = imp_funcs + i
        tidx = m.func_types[i] if i < len(m.func_types) else '?'
        nm = m.func_names.get(fidx)
        label = f' ;; {nm}' if nm else ''
        params = results = ''
        if isinstance(tidx, int) and tidx < len(m.types):
            ps, rs = m.types[tidx]
            params = f' (param {" ".join(ps)})' if ps else ''
            results = f' (result {" ".join(rs)})' if rs else ''
        loc = ''.join(f' (local {t})' * 1 if c == 1 else
                      f' (local {c}×{t})' for c, t in locals_)
        out.append(f'  (func $f{fidx} (type {tidx}){params}{results}'
                   f'{loc}{label}')
        lines, unknown = disassemble(m, start, end)
        out.extend(lines)
        if unknown:
            stopped += 1
        out.append('  )')
    for nm, size in m.customs:
        out.append(f'  ;; custom section "{esc(nm)}" {size} byte')
    out.append(')')
    return '\n'.join(out) + '\n', stopped


def main():
    for arg in sys.argv[1:]:
        path = Path(arg)
        data = path.read_bytes()
        m = Module(data)
        version = parse(m)
        wat, stopped = to_wat(m, version, path.name)
        # Varian glTF dibedakan namanya dari draco_decoder biasa.
        stem = path.stem
        if path.parent.name == 'gltf':
            stem = stem.replace('draco_decoder', 'draco_gltf_decoder')
        out_path = Path(__file__).parent / (stem + '.wat')
        out_path.write_text(wat)
        imp_funcs = sum(1 for x in m.imports if x[2] == 'func')
        print(f'{path.name}: {len(data)} byte -> {out_path.name} '
              f'({out_path.stat().st_size} byte)')
        print(f'  type={len(m.types)} import={len(m.imports)} '
              f'(func {imp_funcs}) export={len(m.exports)} '
              f'fungsi_terdefinisi={len(m.codes)} '
              f'total_fungsi={imp_funcs + len(m.codes)} '
              f'table={len(m.tables)} memory={len(m.memories)} '
              f'global={len(m.globals)} element={len(m.elements)} '
              f'data={len(m.datas)} custom={m.customs}')
        print(f'  fungsi berhenti krn opcode tak dikenal: {stopped}; '
              f'opcode tak dikenal: {m.unknown_opcodes or "tidak ada"}')
        print('  exports: ' + ', '.join(
            f'{nm}({kind} {idx})' for nm, kind, idx in m.exports))


if __name__ == '__main__':
    main()
