#!/usr/bin/env python3


from goat_sdk import QueryBuilder

qb = QueryBuilder("taxon").set_taxa(["Mammalia"], filter_type="tree")
count = qb.count()

print(count)
