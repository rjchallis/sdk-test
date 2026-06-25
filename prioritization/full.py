#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
This is an example of using GoaT SDK to collate sequencing priority data.

The script:
- reads a list of species names
- uses batch lookup to find taxon_ids for those species
- outputs a list of species that could not be unambiguously matched to a taxon_id
- performs a search using lineage_rank_summary to find current sequencing statuses
- outputs a summary of sequencing priorities for the input species
"""

from goat_sdk import QueryBuilder


def read_species_list(file_path):
    with open(file_path, "r") as f:
        species_list = [line.strip() for line in f if line.strip()]
    return species_list


def batch_lookup_taxon_ids(species_list):
    """Lookup taxon IDs for a list of species names."""
    response = QueryBuilder("taxon").lookup_batch(lookups=species_list)
    status = response.get("status")
    lookups = response.get("results")
    taxon_id_map = {}
    if not status or not status.get("success") or not lookups:
        print("Unable to lookup species list")
    for index, lookup in enumerate(lookups):
        status = lookup.get("status")
        if not status:
            print(
                f"No status in lookup result for term '{species_list[index]}': {lookup}"
            )
            taxon_id_map[species_list[index]] = None
            continue
        if not status.get("success"):
            print(
                f"Lookup failed for term '{species_list[index]}': {lookup.get('message')}"
            )
            taxon_id_map[species_list[index]] = None
            continue
        if not status.get("hits", 0) > 0:
            print(f"No hits for term '{species_list[index]}': {lookup}")
            taxon_id_map[species_list[index]] = None
            continue
        first_result = lookup.get("results", [])[0]
        if not first_result:
            print(f"No results for term '{species_list[index]}': {lookup}")
            taxon_id_map[species_list[index]] = None
            continue
        taxon_id = first_result.get("id")
        name = first_result.get("name")
        if taxon_id and name:
            taxon_id_map[species_list[index]] = taxon_id
        elif name:
            print(
                f"No exact match for term '{species_list[index]}', a similar name exists '{name}'"
            )
            taxon_id_map[species_list[index]] = None
        else:
            print(
                f"Missing id or name in lookup result for term '{species_list[index]}': {lookup}"
            )
            taxon_id_map[species_list[index]] = None
    return taxon_id_map


def build_lineage_rank_summary_query(
    taxon_id, fields=None, rank_fields=None, ranks=None
):
    """Builds a query to fetch lineage_rank_summary for a list of taxon IDs."""
    if rank_fields is None:
        rank_fields = []
    if fields is None:
        fields = rank_fields
    else:
        fields = list(set(fields) | set(rank_fields))
    qb = (
        QueryBuilder("taxon")
        .set_taxa([taxon_id], filter_type="name")
        .set_fields(fields)
    )
    if ranks is not None:
        qb.set_lineage_rank_summary(
            [{"rank": rank, "fields": rank_fields} for rank in ranks]
        )
        # qb.set_lineage_summary_mode("background")

    return qb


def batch_search_taxa(taxon_ids):
    """Performs batch search for a list of taxon IDs."""
    fields = [
        "genome_size",
        "sequencing_status_canbp",
        "sequencing_status_dtol",
        "sequencing_status_vgp",
    ]
    rank_fields = {
        "assembly_level": "top_n:4",
        "assembly_span": ["min", "max"],
        "ebp_standard_criteria": "top_n:4",
        "sequencing_status": "top",
    }
    ranks = ["genus", "family"]
    qb = QueryBuilder("taxon")
    # split list into batches of 100
    batch_size = 100
    records = []
    for i in range(0, len(taxon_ids), batch_size):
        batch = taxon_ids[i : i + batch_size]
        # Perform search for each batch
        queries = [
            build_lineage_rank_summary_query(
                taxon_id, fields, list(rank_fields.keys()), ranks
            )
            for taxon_id in batch
        ]
        batch_result = qb.search_batch(queries)
        batch_records = [
            qb.to_flat_records(
                raw_response=result,
                lineage_summary={rank: rank_fields for rank in ranks},
            )
            for result in batch_result
        ]
        records.extend(batch_records)
    return records


def to_tsv(records, file):
    header = None
    with open(file, "wt") as fh:
        for record_set in records:
            for record in record_set:
                if header is None:
                    header = list(record.keys())
                    fh.write("\t".join(header) + "\n")
                row = [str(record.get(column)) for column in header]
                fh.write("\t".join(row) + "\n")


def main():
    # Read species names from a file
    species_list = read_species_list("species_list.txt")
    taxon_id_map = batch_lookup_taxon_ids(species_list)
    print(f"Taxon ID mapping: {taxon_id_map}")
    taxon_ids = list(
        set([value for value in taxon_id_map.values() if value is not None])
    )
    records = batch_search_taxa(taxon_ids)
    to_tsv(records, "results.tsv")


if __name__ == "__main__":
    main()
