#!/usr/bin/env python3
"""Small read-only CLI for the client materials knowledge projection."""
from pathlib import Path
import argparse, sqlite3

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'knowledge-retrieval/02_SOP/client-materials-intake/data/client_materials_knowledge.sqlite3'

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--section', help='section code, e.g. video or project')
    ap.add_argument('--search', help='search requirement labels, purposes, or retrieval questions')
    ap.add_argument('--schema', action='store_true', help='print all sections and fields')
    ap.add_argument('--missing', metavar='PROJECT_ID', help='show required fields still missing for a project')
    args=ap.parse_args()
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    if args.schema or args.section:
        sql='SELECT section_code, code, label, purpose, required_level FROM requirements'
        params=[]
        if args.section: sql += ' WHERE section_code=?'; params.append(args.section)
        sql += ' ORDER BY section_code, id'
        rows=con.execute(sql, params).fetchall()
        for r in rows: print(f"[{r['section_code']}] {r['code']} | {r['label']} | {r['required_level']} | {r['purpose']}")
    if args.search:
        q=f'%{args.search}%'
        rows=con.execute('''SELECT id, question, answer, section_code FROM retrieval_cards
                            WHERE question LIKE ? OR aliases LIKE ? OR answer LIKE ?
                            ORDER BY id''',(q,q,q)).fetchall()
        for r in rows: print(f"{r['id']} [{r['section_code']}] {r['question']}\n  {r['answer']}")
    if args.missing:
        rows=con.execute('''SELECT r.code, r.label, r.section_code
                            FROM requirements r
                            LEFT JOIN project_answers a
                              ON a.requirement_code=r.code AND a.project_id=?
                            WHERE r.required_level='required'
                              AND (a.answer_status IS NULL OR a.answer_status IN ('待补充','待审核'))
                            ORDER BY r.section_code, r.id''',(args.missing,)).fetchall()
        for r in rows: print(f"[{r['section_code']}] {r['code']} | {r['label']}")
    con.close()

if __name__ == '__main__': main()
