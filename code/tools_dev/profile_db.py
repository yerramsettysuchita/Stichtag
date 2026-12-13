"""Audit helper: profile every SQLite file in dataset/ (schema, counts, nulls, distincts, date ranges)."""
import sqlite3, sys, os, re, glob

DS = sys.argv[1]
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")
MAX_LIST = int(sys.argv[2]) if len(sys.argv) > 2 else 40

for path in sorted(glob.glob(os.path.join(DS, "*.sqlite"))):
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    cur = con.cursor()
    print("#" * 100)
    print("DB:", os.path.basename(path))
    objs = cur.execute("select type, name, sql from sqlite_master order by type, name").fetchall()
    for t, n, s in objs:
        print(f"  [{t}] {n}")
        if s:
            print("    " + s.replace("\n", "\n    "))
    for (tname,) in cur.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'").fetchall():
        cols = cur.execute(f'pragma table_info("{tname}")').fetchall()
        n = cur.execute(f'select count(*) from "{tname}"').fetchone()[0]
        print("-" * 100)
        print(f"TABLE {tname}: {n} rows, {len(cols)} columns")
        fks = cur.execute(f'pragma foreign_key_list("{tname}")').fetchall()
        if fks:
            print("  foreign keys:", fks)
        for cid, cname, ctype, notnull, dflt, pk in cols:
            nulls = cur.execute(f'select count(*) from "{tname}" where "{cname}" is null').fetchone()[0]
            empties = cur.execute(f'select count(*) from "{tname}" where trim(cast("{cname}" as text)) = \'\'').fetchone()[0]
            nd = cur.execute(f'select count(distinct "{cname}") from "{tname}"').fetchone()[0]
            types = cur.execute(f'select typeof("{cname}"), count(*) from "{tname}" group by 1').fetchall()
            line = f"  - {cname} ({ctype}{', PK' if pk else ''}{', NOT NULL' if notnull else ''}): nulls={nulls} empty_str={empties} distinct={nd} storage={types}"
            print(line)
            # numeric range
            if any(t in ("integer", "real") for t, _ in types):
                mn, mx, avg = cur.execute(f'select min("{cname}"), max("{cname}"), avg("{cname}") from "{tname}" where typeof("{cname}") in (\'integer\',\'real\')').fetchone()
                print(f"      numeric min={mn} max={mx} avg={avg:.4f}" if avg is not None else "")
            # date range
            sample = cur.execute(f'select "{cname}" from "{tname}" where "{cname}" is not null limit 50').fetchall()
            if sample and all(isinstance(v[0], str) and DATE_RE.match(v[0]) for v in sample):
                mn, mx = cur.execute(f'select min("{cname}"), max("{cname}") from "{tname}" where "{cname}" is not null').fetchone()
                print(f"      date range: {mn} .. {mx}")
            # distinct listing
            if nd <= MAX_LIST:
                vals = cur.execute(f'select "{cname}", count(*) from "{tname}" group by 1 order by 2 desc, 1').fetchall()
                print("      values:", vals)
            else:
                vals = cur.execute(f'select "{cname}" from "{tname}" group by 1 order by 1 limit 6').fetchall()
                print("      first values:", [v[0] if not isinstance(v[0], str) else v[0][:80] for v in vals])
    con.close()
