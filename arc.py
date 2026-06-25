#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
This is an example of using GoaT SDK to generate arc reports.
"""

from goat_sdk import QueryBuilder, ReportBuilder


def main():
    # Build the report configuration
    rb = ReportBuilder("arc")
    rb.set_feature("bioproject=prjna533106")
    rb.set_reference("assembly_level")
    rb.set_context("")

    # add a query per phylum
    query_builders = []
    for phylum in ["Chordata", "Arthropoda"]:
        qb = QueryBuilder("taxon")
        qb.set_taxa(taxa=[phylum], filter_type="tree")
        qb.set_rank("species")
        query_builders.append((qb, rb))

    # Generate the report
    batch_qb = QueryBuilder("taxon")
    results = batch_qb.report_batch(query_builders)
    print(results)


if __name__ == "__main__":
    main()
