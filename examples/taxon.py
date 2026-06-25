#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Defines a function to add taxon filters to a query builder."""

# input is a dict {queryBuilder: querybuilder}
# output is a list of dicts, with modified query_builder and taxon labels


from goat_sdk import QueryBuilder

import yaml


def get_query_builder_index(qb):
    """
    Retrieves the index of a QueryBuilder instance.

    Args:
        qb (QueryBuilder): The QueryBuilder instance.

    Returns:
        str: The index of the QueryBuilder.
    """
    qb_yaml = yaml.safe_load(qb.to_query_yaml())
    return qb_yaml.get("index", "taxon")  # Default to "taxon" if index is not specified


def clone_query_builder(qb, index=None):
    """
    Clones a QueryBuilder instance.

    Args:
        qb (QueryBuilder): The QueryBuilder instance to clone.
        index (str, optional): The index for the new QueryBuilder. If None, it will be the same as the original.

    Returns:
        QueryBuilder: A new QueryBuilder instance with the same configuration as the input.
    """
    if index is None:
        index = get_query_builder_index(qb)
    qb_copy = QueryBuilder(index)
    qb_copy.merge(qb)  # Merge the original query builder into the copy
    return qb_copy


def add_taxon_filters(query_builder_dict):
    """
    Adds taxon filters to a query builder dictionary.

    Args:
        query_builder_dict (dict): A dictionary containing a query builder.

    Returns:
        dict: A dictionary with the modified query builder and taxon labels.
    """
    query_builders = []
    qb = query_builder_dict.get("query_builder")
    if qb is None:
        raise ValueError("The input dictionary must contain a 'query_builder' key.")
    qb_index = get_query_builder_index(qb)

    # Add taxon filters to the query builder
    label = "single exact taxon id"
    qb_copy = clone_query_builder(qb, qb_index)
    qb_copy.set_taxa(taxa=["9612"], filter_type="name")
    query_builders.append({"query_builder": qb_copy, "taxon_label": label})

    label = "multiple exact taxon ids"
    qb_copy = clone_query_builder(qb, qb_index)
    qb_copy.merge(qb)  # Create a copy of the original query builder
    qb_copy.set_taxa(taxa=["9612", "9627"], filter_type="name")
    query_builders.append({"query_builder": qb_copy, "taxon_label": label})

    label = "single parent taxon id"
    qb_copy = clone_query_builder(qb, qb_index)
    qb_copy.set_taxa(taxa=["9612"], filter_type="tree")
    query_builders.append({"query_builder": qb_copy, "taxon_label": label})

    label = "multiple parent taxon ids"
    qb_copy = clone_query_builder(qb, qb_index)
    qb_copy.merge(qb)  # Create a copy of the original query builder
    qb_copy.set_taxa(taxa=["9612", "9627"], filter_type="tree")
    query_builders.append({"query_builder": qb_copy, "taxon_label": label})

    label = "negate taxon id"
    qb_copy = clone_query_builder(qb, qb_index)
    qb_copy.merge(qb)  # Create a copy of the original query builder
    qb_copy.set_taxa(taxa=["9612", "!9615"], filter_type="tree")
    query_builders.append({"query_builder": qb_copy, "taxon_label": label})

    return query_builders


if __name__ == "__main__":
    # Example usage
    qb = QueryBuilder("taxon")
    query_builder_dict = {"query_builder": qb}
    modified_query_builders = add_taxon_filters(query_builder_dict)
    for item in modified_query_builders:
        count = item["query_builder"].count()
        print(f"Count for {item['taxon_label']}: {count}")
