# -*- coding: utf-8 -*-
r"""
Master Builder for 40-page Expanded Master Thesis
Combines all sections from thesis_sections/ into reports/final/main.tex (relative to the repository root)
"""

import sys, os

# Add scripts directory to path
sys.path.insert(0, os.path.dirname(__file__))

from thesis_sections.frontmatter import FRONTMATTER
from thesis_sections.ch1_intro import CH1_INTRO
from thesis_sections.ch2_literature import CH2_LITERATURE
from thesis_sections.ch3_methodology import CH3_METHODOLOGY
from thesis_sections.ch4_experiments import CH4_EXPERIMENTS
from thesis_sections.ch5_results import CH5_RESULTS
from thesis_sections.ch5b_coldstart import CH5B_COLDSTART
from thesis_sections.ch5c_demo import CH5C_DEMO
from thesis_sections.ch6_conclusion import CH6_CONCLUSION, CH7_BACKMATTER

def main():
    tex_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'reports', 'final', 'main.tex')
    tex_path = os.path.normpath(tex_path)
    
    sections = [
        FRONTMATTER,
        CH1_INTRO,
        CH2_LITERATURE,
        CH3_METHODOLOGY,
        CH4_EXPERIMENTS,
        CH5_RESULTS,
        CH5B_COLDSTART,
        CH5C_DEMO,
        CH6_CONCLUSION,
        CH7_BACKMATTER
    ]
    
    full_doc = "\n\n".join(sections)
    
    with open(tex_path, 'w', encoding='utf-8') as f:
        f.write(full_doc)
        
    print(f"Generated {tex_path} successfully!")
    print(f"Total characters: {len(full_doc)}")
    print(f"Total lines: {full_doc.count(chr(10)) + 1}")

if __name__ == '__main__':
    main()
