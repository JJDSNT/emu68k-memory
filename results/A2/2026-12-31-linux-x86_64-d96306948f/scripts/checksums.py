#!/usr/bin/env python3
"""Freeze campaign content; publication receipt is appended after evidence push."""
from common import *
paths=[p for p in sorted(CAMPAIGN.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name not in ('CHECKSUMS.sha256','PUBLICATION.md')]
(CAMPAIGN/'CHECKSUMS.sha256').write_text(''.join(sha(p)+'  '+str(p.relative_to(CAMPAIGN))+'\n' for p in paths))
print('CHECKSUMS',len(paths),'artifacts; excludes self, Python cache and post-publication receipt')
