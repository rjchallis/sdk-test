#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# minimal prioritisation helper script
from goat_sdk import QueryBuilder


# 1) Read species names
#    This function assumes a text file with one species name per line
#    and ignores blank lines.
def read_species_list(path):
    with open(path) as f:
        return [s.strip() for s in f if s.strip()]


# 2) Batch lookup: returns {name: taxon_id or None}
#    The full lookup result may also include multiple direct matches
#    or spellcheck suggestions for names without an exact match, but
#    these are ignored here for simplicity.
def batch_lookup_taxon_ids(names):
    resp = QueryBuilder("taxon").lookup_batch(lookups=names)
    results = resp.get("results", [])
    mapping = {}
    for name, item in zip(names, results):
        st = item.get("status", {})
        if st.get("success") and st.get("hits", 0) > 0:
            first = item.get("results", [None])[0]
            mapping[name] = first.get("id") if first else None
        else:
            mapping[name] = None
    return mapping


# 3) Build queries and run batch summary
#    This function builds a QueryBuilder for each taxon_id and requests a
#    lineage_rank_summary to get information at the genus and family ranks.
#    The results are flattened into a list of records, one per taxon_id.
def batch_lineage_summary(taxon_ids):
    qb = QueryBuilder("taxon")
    # fields and rank summary you care about:
    fields = ["genome_size", "sequencing_status_canbp", "sequencing_status_dtol"]
    rank_fields = ["assembly_level", "sequencing_status"]
    # build one QueryBuilder per taxon id
    queries = []
    for tid in taxon_ids:
        q = QueryBuilder("taxon").set_taxa([tid], filter_type="name").set_fields(fields)
        q.set_lineage_rank_summary([{"rank": "genus", "fields": rank_fields},
                                    {"rank": "family", "fields": rank_fields}])
        queries.append(q)
    # run batch search (requests the server for all queries)
    raw_batch_results = qb.search_batch(queries)
    # flatten using SDK helper (keep lineage_summary param simple)
    flattened = [
        qb.to_flat_records(raw_response=r, lineage_summary={"genus": rank_fields, "family": rank_fields})
        for r in raw_batch_results
    ]
    return flattened


# 4) Write TSV
def to_tsv(records, out):
    header = None
    with open(out, "w") as fh:
        for recs in records:
            for r in recs:
                if header is None:
                    header = list(r.keys())
                    fh.write("\t".join(header) + "\n")
                fh.write("\t".join(str(r.get(c, "")) for c in header) + "\n")


if __name__ == "__main__":
    species = read_species_list("species_list.txt")
    mapping = batch_lookup_taxon_ids(species)
    taxon_ids = [v for v in mapping.values() if v]
    records = batch_lineage_summary(taxon_ids)
    to_tsv(records, "results.tsv")
