# MUSE SKILLS UPGRADE v4 — IMPLEMENTATION GUIDE

**Status:** READY FOR CODING  
**Complexity:** VERY TECHNICAL  
**Audience:** Developers, Architects  

---

## PART 1: PROJECT STRUCTURE

```
muse-skills/
├── custom-skills/
│   └── skill-brain/
│       ├── scripts/
│       │   ├── brain.py              # Keep existing
│       │   ├── brain_v4.py           # NEW: v4 extensions
│       │   ├── cache_manager.py      # NEW: Layer 1
│       │   ├── signal_tracker.py     # NEW: Layer 2-3
│       │   ├── semantic_router.py    # NEW: Layer 4
│       │   ├── interaction_matrix.py # NEW: Layer 5
│       │   ├── predictor.py          # NEW: Layer 6
│       │   └── ml_quality.py         # NEW: Layer 7
│       ├── SKILL.md                  # Keep existing
│       └── skill.yaml                # Keep existing (add v4 config)
├── .skill-brain/
│   ├── cache/                        # NEW: Caching layer
│   │   ├── MANIFEST.json
│   │   └── v3/
│   ├── signals/                      # NEW: Signal tracking
│   │   ├── skill_brain_signal.json
│   │   └── <skill_name>_signal.json
│   ├── health/                       # NEW: Health dashboard
│   │   ├── health_dashboard.json
│   │   └── <skill_name>_health.json
│   ├── interactions/                 # NEW: Interaction matrix
│   │   ├── interaction_matrix.json
│   │   └── interaction_log.jsonl
│   ├── patterns/                     # NEW: Auto-generated patterns
│   │   ├── pattern_library.json
│   │   └── auto_patterns_log.jsonl
│   └── locks/                        # NEW: Concurrency control
│       └── *.lock
└── tests/
    └── test_v4_layers.py            # NEW: Comprehensive tests
```

---

## PART 2: LAYER 1 IMPLEMENTATION — CACHING

### File: `cache_manager.py`

```python
#!/usr/bin/env python3
"""
Layer 1: Smart Caching & Parallelization
Handles caching dengan automatic invalidation.
"""

import json
import hashlib
import os
from pathlib import Path
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Optional, Tuple
import threading

class SkillCache:
    def __init__(self, cache_dir: str, manifest_file: str):
        self.cache_dir = Path(cache_dir)
        self.manifest_file = Path(manifest_file)
        self.lock = threading.Lock()
        
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        (self.cache_dir / "v3").mkdir(parents=True, exist_ok=True)
        (self.cache_dir / "lock").mkdir(parents=True, exist_ok=True)
        
        self.manifest = self._load_manifest()
        self.local_hashes = self._compute_hashes()
        self.dirty = self.manifest != self.local_hashes
        
    def _load_manifest(self) -> Dict:
        """Load cached manifest atau return empty"""
        if self.manifest_file.exists():
            try:
                with open(self.manifest_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
        
    def _compute_hashes(self) -> Dict:
        """Compute SHA-256 hashes semua skill files"""
        hashes = {}
        
        # Scan ~/workspace/custom-skills/ dan ~/workspace/builtin-skills/
        for skill_path in Path.home().glob("workspace/*-skills/*/SKILL.md"):
            skill_name = skill_path.parent.name
            
            with open(skill_path, 'rb') as f:
                file_hash = hashlib.sha256(f.read()).hexdigest()
                hashes[skill_name] = {
                    'hash': file_hash,
                    'timestamp': datetime.now().isoformat(),
                    'path': str(skill_path)
                }
        
        return hashes
        
    def should_reread_skill(self, skill_name: str) -> bool:
        """Check apakah skill berubah sejak last read"""
        if skill_name not in self.local_hashes:
            return True  # New skill
            
        cached = self.manifest.get(skill_name, {})
        actual = self.local_hashes[skill_name]
        
        return cached.get('hash') != actual.get('hash')
        
    def invalidate(self, skill_name: str):
        """Mark skill as needing re-read"""
        with self.lock:
            if skill_name in self.manifest:
                self.manifest[skill_name]['_invalidate'] = True
                self._write_manifest()
                
    def get_read_parts(self, skill_name: str, job_id: str) -> Optional[Dict]:
        """Get cached bagian skill atau None jika perlu fresh read"""
        if self.should_reread_skill(skill_name):
            return None  # trigger fresh read
            
        cache_file = self.cache_dir / "v3" / f"{skill_name}.json"
        
        if cache_file.exists():
            try:
                with open(cache_file, 'r') as f:
                    cached = json.load(f)
                    cached['_from_cache'] = True
                    cached['_cache_age_minutes'] = self._get_age_minutes(skill_name)
                    cached['_job_id'] = job_id
                    return cached
            except:
                return None
        
        return None
        
    def save_read_parts(self, skill_name: str, parts: Dict):
        """Cache hasil read"""
        with self.lock:
            cache_file = self.cache_dir / "v3" / f"{skill_name}.json"
            
            # Add metadata
            cached = {
                **parts,
                '_cached_at': datetime.now().isoformat(),
                '_skill_hash': self.local_hashes.get(skill_name, {}).get('hash')
            }
            
            with open(cache_file, 'w') as f:
                json.dump(cached, f, indent=2)
                
            # Update manifest
            if skill_name not in self.manifest:
                self.manifest[skill_name] = {}
            self.manifest[skill_name].update(self.local_hashes[skill_name])
            self._write_manifest()
            
    def invalidate_if_stale(self, days: int = 1):
        """Invalidate cache yang lebih old dari X hari"""
        cutoff = datetime.now() - timedelta(days=days)
        
        for skill_name, info in self.manifest.items():
            if '_cached_at' in info:
                cached_at = datetime.fromisoformat(info['_cached_at'])
                if cached_at < cutoff:
                    self.invalidate(skill_name)
                    
    def _get_age_minutes(self, skill_name: str) -> int:
        """Berapa menit skill sudah di-cache"""
        info = self.manifest.get(skill_name, {})
        if '_cached_at' not in info:
            return 999
            
        cached_at = datetime.fromisoformat(info['_cached_at'])
        age = datetime.now() - cached_at
        return int(age.total_seconds() / 60)
        
    def _write_manifest(self):
        """Write manifest ke disk"""
        with open(self.manifest_file, 'w') as f:
            json.dump(self.manifest, f, indent=2)
            
    def sweep(self, force: bool = False) -> Dict:
        """Invalidate semua cache atau hanya stale"""
        self.invalidate_if_stale(days=1 if not force else 0)
        
        return {
            'timestamp': datetime.now().isoformat(),
            'force': force,
            'invalidated_count': sum(
                1 for info in self.manifest.values()
                if info.get('_invalidate', False)
            )
        }


class ParallelSkillReader:
    """Baca multiple skills concurrently"""
    
    def __init__(self, cache: SkillCache, skill_brain_instance):
        self.cache = cache
        self.skill_brain = skill_brain_instance
        
    def read_many_parallel(
        self, 
        skill_names: List[str],
        max_workers: int = 3,
        job_id: str = None
    ) -> Dict[str, Dict]:
        """Read multiple skills in parallel"""
        
        if not skill_names:
            return {}
            
        # Prioritize by cache hit
        sorted_names = sorted(
            skill_names,
            key=lambda s: (self.cache.should_reread_skill(s), s)
        )
        
        results = {}
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            
            for skill_name in sorted_names:
                # Try cache first
                cached = self.cache.get_read_parts(skill_name, job_id)
                if cached:
                    results[skill_name] = cached
                else:
                    # Submit to thread pool
                    future = executor.submit(
                        self.skill_brain.read,
                        skill_name
                    )
                    futures[future] = skill_name
            
            # Collect results
            for future in as_completed(futures):
                skill_name = futures[future]
                try:
                    result = future.result()
                    self.cache.save_read_parts(skill_name, result)
                    results[skill_name] = result
                except Exception as e:
                    results[skill_name] = {
                        'error': str(e),
                        'skill': skill_name
                    }
        
        return results
```

### Integration ke brain.py

```python
# Di brain.py, tambah:

from cache_manager import SkillCache, ParallelSkillReader

class SkillBrain:
    def __init__(self, ...):
        # ... existing code ...
        self.cache = SkillCache(
            cache_dir=os.path.expanduser("~/workspace/.skill-brain/cache"),
            manifest_file=os.path.expanduser("~/workspace/.skill-brain/cache/MANIFEST.json")
        )
        self.parallel_reader = ParallelSkillReader(self.cache, self)
        
    def read_many_with_cache(self, skill_names: List[str]) -> Dict:
        """Public API: read dengan caching"""
        return self.parallel_reader.read_many_parallel(skill_names)
```

---

## PART 3: LAYER 2 IMPLEMENTATION — SIGNAL TRACKING

### File: `signal_tracker.py`

```python
#!/usr/bin/env python3
"""
Layer 2: Detailed Signal Tracking
Track setiap change dengan metadata lengkap.
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
import uuid

class SignalTracker:
    def __init__(self, signals_dir: str):
        self.signals_dir = Path(signals_dir)
        self.signals_dir.mkdir(parents=True, exist_ok=True)
        
    def emit_signal(
        self,
        skill_name: str,
        signal_type: str,
        content: Dict[str, Any],
        job_id: Optional[str] = None
    ):
        """Emit signal dengan full metadata"""
        
        signal = {
            'timestamp': datetime.now().isoformat(),
            'signal_id': str(uuid.uuid4()),
            'skill_name': skill_name,
            'signal_type': signal_type,  # ERROR_PATTERN, CHANGE_DETECTED, GATE_FAIL, etc
            'job_id': job_id,
            **content
        }
        
        # Write to log (append-only)
        log_file = self.signals_dir / "signal_log.jsonl"
        with open(log_file, 'a') as f:
            f.write(json.dumps(signal) + '\n')
        
        # Update skill-specific signal file
        skill_signal_file = self.signals_dir / f"{skill_name}_signal.json"
        
        if skill_signal_file.exists():
            with open(skill_signal_file, 'r') as f:
                skill_signals = json.load(f)
        else:
            skill_signals = {
                'skill_name': skill_name,
                'created_at': datetime.now().isoformat(),
                'signals': []
            }
        
        skill_signals['signals'].append(signal)
        skill_signals['last_signal_at'] = signal['timestamp']
        
        # Keep last 100 signals only
        if len(skill_signals['signals']) > 100:
            skill_signals['signals'] = skill_signals['signals'][-100:]
        
        with open(skill_signal_file, 'w') as f:
            json.dump(skill_signals, f, indent=2)
            
    def get_signals_for_skill(
        self, 
        skill_name: str,
        signal_type: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict]:
        """Get signals untuk skill"""
        
        skill_signal_file = self.signals_dir / f"{skill_name}_signal.json"
        
        if not skill_signal_file.exists():
            return []
        
        with open(skill_signal_file, 'r') as f:
            skill_signals = json.load(f)
        
        signals = skill_signals.get('signals', [])
        
        # Filter by type jika ada
        if signal_type:
            signals = [s for s in signals if s.get('signal_type') == signal_type]
        
        # Return most recent
        return sorted(
            signals,
            key=lambda s: s.get('timestamp', ''),
            reverse=True
        )[:limit]
        
    def compute_metrics_for_skill(self, skill_name: str) -> Dict:
        """Compute aggregate metrics dari signals"""
        
        signals = self.get_signals_for_skill(skill_name, limit=1000)
        
        if not signals:
            return {
                'skill_name': skill_name,
                'total_signals': 0,
                'metrics': {}
            }
        
        # Count by type
        signal_types = {}
        for signal in signals:
            sig_type = signal.get('signal_type', 'unknown')
            signal_types[sig_type] = signal_types.get(sig_type, 0) + 1
        
        # Average gate pass rate
        gate_signals = [
            s for s in signals 
            if s.get('signal_type') in ['GATE_PASS', 'GATE_FAIL']
        ]
        
        gate_pass_rate = 1.0
        if gate_signals:
            passes = len([s for s in gate_signals if s['signal_type'] == 'GATE_PASS'])
            gate_pass_rate = passes / len(gate_signals)
        
        return {
            'skill_name': skill_name,
            'total_signals': len(signals),
            'signal_types': signal_types,
            'gate_pass_rate': gate_pass_rate,
            'metrics': {
                'errors_prevented_30d': sum(
                    1 for s in signals
                    if s.get('signal_type') == 'ERROR_PREVENTED'
                ),
                'times_triggered_last_job': len([
                    s for s in signals[:5]  # Last 5 signals
                    if 'job_id' in s
                ]),
            }
        }
```

---

## PART 4: LAYER 3 IMPLEMENTATION — SKILL HEALTH DASHBOARD

### File: `health_dashboard.py`

```python
#!/usr/bin/env python3
"""
Layer 3: Skill Health Dashboard
Compute comprehensive health scores.
"""

import json
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import re

class SkillHealthDashboard:
    def __init__(self, health_dir: str, signals_dir: str, skills_home: str):
        self.health_dir = Path(health_dir)
        self.health_dir.mkdir(parents=True, exist_ok=True)
        self.signals_dir = Path(signals_dir)
        self.skills_home = Path(skills_home)
        
    def compute_health_score(self, skill_name: str) -> Dict:
        """Compute comprehensive health score (0-1)"""
        
        metrics = {
            'recency': self._metric_recency(skill_name),
            'coverage': self._metric_coverage(skill_name),
            'clarity': self._metric_clarity(skill_name),
            'consistency': self._metric_consistency(skill_name),
            'relevance': self._metric_relevance(skill_name),
        }
        
        weights = {
            'recency': 0.15,
            'coverage': 0.15,
            'clarity': 0.10,
            'consistency': 0.15,
            'relevance': 0.45,  # Most important
        }
        
        health_score = sum(
            metrics.get(k, 0.0) * weights[k]
            for k in weights.keys()
        )
        
        return {
            'skill_name': skill_name,
            'health_score': round(min(1.0, max(0.0, health_score)), 3),
            'grade': self._grade_health(health_score),
            'metrics': metrics,
            'recommended_actions': self._recommend_actions(skill_name, metrics),
            'computed_at': datetime.now().isoformat(),
        }
        
    def _metric_recency(self, skill_name: str) -> float:
        """Score based on last update time"""
        skill_path = self._find_skill_path(skill_name)
        
        if not skill_path:
            return 0.0
        
        last_modified = datetime.fromtimestamp(skill_path.stat().st_mtime)
        days_ago = (datetime.now() - last_modified).days
        
        # Expected cadence: weekly for active, monthly for stable
        expected_days = 7  # Default
        
        if days_ago < expected_days:
            return 1.0
        elif days_ago < expected_days * 4:
            return 0.5
        elif days_ago < expected_days * 12:  # 3 months
            return 0.2
        else:
            return 0.0
            
    def _metric_coverage(self, skill_name: str) -> float:
        """Score based on section completeness"""
        skill_md = self._load_skill_md(skill_name)
        
        if not skill_md:
            return 0.0
        
        # Required sections
        required = {
            'description': False,
            'examples': False,
            'edge_cases': False,
            'best_practices': False,
        }
        
        content = skill_md.lower()
        
        required['description'] = '##' in content and len(content) > 500
        required['examples'] = '```' in content or '- ' in content
        required['edge_cases'] = 'edge' in content or 'except' in content
        required['best_practices'] = 'best' in content or 'practice' in content
        
        coverage = sum(required.values()) / len(required)
        
        # Bonus for examples count
        examples_count = content.count('```')
        example_bonus = min(0.2, examples_count * 0.04)
        
        return min(1.0, coverage + example_bonus)
        
    def _metric_clarity(self, skill_name: str) -> float:
        """Score based on writing quality"""
        skill_md = self._load_skill_md(skill_name)
        
        if not skill_md:
            return 0.0
        
        clarity_score = 1.0
        
        # Penalty for long sentences (>30 words)
        sentences = skill_md.split('.')
        long_sentences = sum(
            1 for s in sentences
            if len(s.split()) > 30
        ) / len(sentences) if sentences else 0
        clarity_score -= long_sentences * 0.3
        
        # Penalty for passive voice (is, are, was, were)
        passive_matches = len(re.findall(r'\b(is|are|was|were)\b', skill_md))
        passive_ratio = passive_matches / len(skill_md.split()) if skill_md else 0
        clarity_score -= min(0.2, passive_ratio * 0.5)
        
        # Bonus for formatting
        has_headers = '##' in skill_md
        has_code = '```' in skill_md
        has_lists = '- ' in skill_md
        
        formatting_bonus = sum([has_headers, has_code, has_lists]) * 0.1
        clarity_score += formatting_bonus
        
        return min(1.0, max(0.0, clarity_score))
        
    def _metric_consistency(self, skill_name: str) -> float:
        """Score based on internal consistency"""
        skill_md = self._load_skill_md(skill_name)
        
        if not skill_md:
            return 0.5
        
        # Look for contradictions (simple heuristic)
        inconsistencies = 0
        
        # Check for conflicting terms
        if 'must' in skill_md and 'optional' in skill_md:
            inconsistencies += 1
        if 'required' in skill_md and 'skip' in skill_md:
            inconsistencies += 1
        if 'always' in skill_md and 'never' in skill_md:
            inconsistencies += 1
            
        consistency_score = max(0.0, 1.0 - (inconsistencies * 0.2))
        
        return consistency_score
        
    def _metric_relevance(self, skill_name: str) -> float:
        """Score based on how often used in jobs"""
        # Load signal metrics
        signal_file = self.signals_dir / f"{skill_name}_signal.json"
        
        if not signal_file.exists():
            return 0.1  # Never used = low relevance
        
        with open(signal_file, 'r') as f:
            signals = json.load(f)
        
        total_signals = len(signals.get('signals', []))
        
        # Count successful uses in last 30 days
        cutoff = datetime.now() - timedelta(days=30)
        recent_success = 0
        
        for signal in signals.get('signals', []):
            timestamp = signal.get('timestamp', '')
            if datetime.fromisoformat(timestamp) > cutoff:
                if signal.get('signal_type') in ['GATE_PASS', 'JOB_SUCCESS']:
                    recent_success += 1
        
        relevance = min(1.0, (total_signals + recent_success) / 20)
        
        return relevance
        
    def _grade_health(self, score: float) -> str:
        """Convert score to grade"""
        if score >= 0.9:
            return 'A+'
        elif score >= 0.8:
            return 'A'
        elif score >= 0.7:
            return 'B'
        elif score >= 0.6:
            return 'C'
        elif score >= 0.4:
            return 'D'
        else:
            return 'F'
            
    def _recommend_actions(self, skill_name: str, metrics: Dict) -> List[str]:
        """Recommend actions based on metrics"""
        actions = []
        
        if metrics['recency'] < 0.5:
            actions.append('UPDATE: Skill is stale (>1 month old)')
        
        if metrics['coverage'] < 0.7:
            actions.append('ADD: Missing sections or examples')
        
        if metrics['clarity'] < 0.6:
            actions.append('REWRITE: Improve clarity and readability')
        
        if metrics['relevance'] < 0.2:
            actions.append('REVIEW: Skill rarely used, check if still needed')
        
        return actions
        
    def _load_skill_md(self, skill_name: str) -> Optional[str]:
        """Load skill markdown content"""
        skill_path = self._find_skill_path(skill_name)
        
        if not skill_path:
            return None
        
        try:
            with open(skill_path, 'r') as f:
                return f.read()
        except:
            return None
            
    def _find_skill_path(self, skill_name: str) -> Optional[Path]:
        """Find skill SKILL.md file"""
        # Check custom-skills first
        custom = self.skills_home / "custom-skills" / skill_name / "SKILL.md"
        if custom.exists():
            return custom
        
        # Check builtin-skills
        builtin = self.skills_home / "builtin-skills" / skill_name / "SKILL.md"
        if builtin.exists():
            return builtin
        
        return None
        
    def build_dashboard(self) -> Dict:
        """Build complete health dashboard"""
        health_scores = []
        
        # Scan semua skills
        for skill_path in self.skills_home.glob("*-skills/*/SKILL.md"):
            skill_name = skill_path.parent.name
            health = self.compute_health_score(skill_name)
            health_scores.append(health)
        
        # Sort by health score
        health_scores = sorted(
            health_scores,
            key=lambda x: x['health_score'],
            reverse=True
        )
        
        dashboard = {
            'generated_at': datetime.now().isoformat(),
            'total_skills': len(health_scores),
            'avg_health': sum(h['health_score'] for h in health_scores) / len(health_scores) if health_scores else 0.0,
            'by_grade': {
                'A+': len([h for h in health_scores if h['grade'] == 'A+']),
                'A': len([h for h in health_scores if h['grade'] == 'A']),
                'B': len([h for h in health_scores if h['grade'] == 'B']),
                'C': len([h for h in health_scores if h['grade'] == 'C']),
                'D': len([h for h in health_scores if h['grade'] == 'D']),
                'F': len([h for h in health_scores if h['grade'] == 'F']),
            },
            'skills': health_scores,
        }
        
        # Save dashboard
        dashboard_file = self.health_dir / "health_dashboard.json"
        with open(dashboard_file, 'w') as f:
            json.dump(dashboard, f, indent=2)
        
        return dashboard
```

**Jalankan:**

```bash
python3 -c "
from health_dashboard import SkillHealthDashboard
hd = SkillHealthDashboard(
    health_dir=os.path.expanduser('~/workspace/.skill-brain/health'),
    signals_dir=os.path.expanduser('~/workspace/.skill-brain/signals'),
    skills_home=os.path.expanduser('~/workspace')
)
dashboard = hd.build_dashboard()
print(f'Dashboard built: {dashboard[\"generated_at\"]}')
print(f'Avg health: {dashboard[\"avg_health\"]:.2f}')
"
```

---

## PART 5: TESTING FRAMEWORK

### File: `tests/test_v4_layers.py`

```python
#!/usr/bin/env python3
"""
Comprehensive tests untuk v4 layers.
Jalankan: pytest test_v4_layers.py -v
"""

import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime, timedelta

# Imports dari v4 modules
from cache_manager import SkillCache
from signal_tracker import SignalTracker
from health_dashboard import SkillHealthDashboard

class TestLayer1Caching:
    """Test Layer 1: Caching & Parallelization"""
    
    def test_cache_detects_changed_skill(self):
        """Cache should detect when skill file changes"""
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = SkillCache(tmpdir, f"{tmpdir}/manifest.json")
            
            # Initial state
            assert not cache.should_reread_skill("test-skill")
            
            # Simulate file change
            cache.local_hashes["test-skill"] = {
                'hash': 'new_hash_123',
                'timestamp': datetime.now().isoformat()
            }
            
            # Should detect change
            assert cache.should_reread_skill("test-skill")
            
    def test_cache_save_and_retrieve(self):
        """Cache should save and retrieve skill parts"""
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = SkillCache(tmpdir, f"{tmpdir}/manifest.json")
            
            skill_data = {
                'skill_name': 'test-skill',
                'parts': ['part1', 'part2']
            }
            
            # Save
            cache.save_read_parts("test-skill", skill_data)
            
            # Retrieve
            retrieved = cache.get_read_parts("test-skill", "job123")
            assert retrieved is not None
            assert retrieved['skill_name'] == 'test-skill'
            assert retrieved['_from_cache'] == True
            
    def test_cache_invalidation(self):
        """Cache should invalidate on demand"""
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = SkillCache(tmpdir, f"{tmpdir}/manifest.json")
            
            # Setup
            cache.manifest['test-skill'] = {'hash': 'abc'}
            
            # Invalidate
            cache.invalidate('test-skill')
            
            # Check
            assert cache.manifest['test-skill'].get('_invalidate') == True

class TestLayer2Signals:
    """Test Layer 2: Signal Tracking"""
    
    def test_signal_emission(self):
        """Should emit and store signals"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tracker = SignalTracker(tmpdir)
            
            # Emit signal
            tracker.emit_signal(
                skill_name='test-skill',
                signal_type='TEST_SIGNAL',
                content={'test': True},
                job_id='job123'
            )
            
            # Retrieve
            signals = tracker.get_signals_for_skill('test-skill')
            assert len(signals) > 0
            assert signals[0]['signal_type'] == 'TEST_SIGNAL'
            
    def test_signal_metrics(self):
        """Should compute metrics from signals"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tracker = SignalTracker(tmpdir)
            
            # Emit multiple signals
            for i in range(5):
                tracker.emit_signal(
                    skill_name='test-skill',
                    signal_type='GATE_PASS' if i % 2 == 0 else 'GATE_FAIL',
                    content={'iteration': i}
                )
            
            # Compute metrics
            metrics = tracker.compute_metrics_for_skill('test-skill')
            
            assert metrics['total_signals'] == 5
            assert 'GATE_PASS' in metrics['signal_types']
            assert metrics['gate_pass_rate'] >= 0.4

class TestLayer3Health:
    """Test Layer 3: Health Dashboard"""
    
    def test_health_score_range(self):
        """Health score should be 0-1"""
        with tempfile.TemporaryDirectory() as tmpdir:
            hd = SkillHealthDashboard(
                tmpdir,
                tmpdir,
                tmpdir
            )
            
            # Create dummy skill file
            skill_dir = Path(tmpdir) / "custom-skills" / "test-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text("# Test\n\nContent here")
            
            health = hd.compute_health_score("test-skill")
            
            assert 0.0 <= health['health_score'] <= 1.0
            assert health['grade'] in ['A+', 'A', 'B', 'C', 'D', 'F']
            
    def test_health_grading(self):
        """Health score should correctly grade"""
        with tempfile.TemporaryDirectory() as tmpdir:
            hd = SkillHealthDashboard(tmpdir, tmpdir, tmpdir)
            
            assert hd._grade_health(0.95) == 'A+'
            assert hd._grade_health(0.85) == 'A'
            assert hd._grade_health(0.75) == 'B'
            assert hd._grade_health(0.65) == 'C'
            assert hd._grade_health(0.45) == 'D'
            assert hd._grade_health(0.15) == 'F'

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
```

---

## PART 6: INTEGRATION CHECKLIST

### Before Deployment

- [ ] All tests pass: `pytest test_v4_layers.py -v`
- [ ] No breaking changes to existing `brain.py`
- [ ] Backward compatibility verified
- [ ] Documentation updated
- [ ] Team trained on new features

### Phased Rollout Plan

```
Week 1:
  - Deploy Layer 1 (caching) with flag --enable-cache
  - Monitor cache hit rate, false negatives
  - Collect baseline metrics

Week 2:
  - Deploy Layer 2 (signals) with flag --signal-tracking
  - Deploy Layer 3 (health) as read-only dashboard
  - Validate accuracy of health scores

Week 3+:
  - Deploy remaining layers gradually
  - Gather feedback
  - Optimize based on real usage
```

---

## PART 7: CONFIGURATION FILE

### Add to `skill.yaml`

```yaml
version: "4.0.0"

brain:
  v3:
    enabled: true
    # Existing v3 config
    
  v4:
    enabled: false  # Set to true when ready
    
    layers:
      caching:
        enabled: false
        cache_dir: ~/.skill-brain/cache
        ttl_days: 1
        max_cache_size_mb: 500
        parallel_readers: 3
        
      signals:
        enabled: false
        signals_dir: ~/.skill-brain/signals
        log_retention_days: 90
        
      health:
        enabled: false
        health_dir: ~/.skill-brain/health
        refresh_interval_hours: 1
        
      routing:
        semantic: false
        context_aware: false
        
      interactions:
        enabled: false
        interactions_dir: ~/.skill-brain/interactions
        
      prediction:
        enabled: false
        predict_gaps_days_ahead: 7
        
      ml:
        enabled: false
        quality_estimation: false
        pattern_library_auto: false
```

---

**Next Step:** Implement layers secara gradual, test thoroughly, deploy dengan confidence.
