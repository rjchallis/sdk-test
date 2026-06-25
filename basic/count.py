#!/usr/bin/env python3

"""
This is an example of using GoaT SDK to generate simple queries.
"""

import goat_sdk as sdk


def orig():
    # Create a query builder for goat
    qb = sdk.QueryBuilder("assembly")

    # Add filter: assembly_span >= 3000000000
    qb.add_attribute("assembly_span", operator=">=", value="3000000000")
    # Add filter: assembly_level eq chromosome
    qb.add_attribute("assembly_level", operator="eq", value="chromosome")

    # Sort by assembly_span desc
    qb.set_sort([("assembly_span", "desc")])

    # Select specific fields
    qb.add_field("assembly_accession")
    qb.add_field("scientific_name")
    qb.add_field("assembly_span")

    # Build the query URL
    url = qb.to_v2_url()
    print(f"Query URL: {url}")

    # Fetch results
    results = qb.search()
    print(results)


def count_all_taxa():
    # Create a query builder for goat
    qb = sdk.QueryBuilder("taxon")

    # Get count of results
    count = qb.count()
    print(f"Count of all taxa: {count}")


def count_all_assemblies():
    # Create a query builder for goat
    qb = sdk.QueryBuilder("assembly")

    # Get count of results
    count = qb.count()
    print(f"Count of all assemblies: {count}")


def count_all_taxa_at_rank(rank):
    # Create a query builder for goat
    qb = sdk.QueryBuilder("taxon")

    # Add filter for rank
    qb.set_taxa(["2759"], filter_type="tree")  # Filter to Eukaryota and descendants
    qb.set_rank(rank)

    # Get count of results
    count = qb.count()
    print(f"Count of all taxa at rank {rank}: {count}")

    yaml = qb.to_query_yaml()
    print(f"YAML query:\n{yaml}")


def count_all_species_in_chordata_with_2_to_3_gb_assembly_spans():
    # Create a query builder for goat
    qb = sdk.QueryBuilder("assembly")

    # Add filters
    qb.set_taxa(["Chordata"], filter_type="tree")  # Filter to Chordata and descendants
    qb.set_rank("species")
    qb.add_attribute("assembly_span", operator=">=", value="2000000000")
    qb.add_attribute("assembly_span", operator="<=", value="3000000000")

    # Get count of results
    count = qb.count()
    print(f"Count of all species in Chordata with 2 to 3 Gb assembly spans: {count}")


def count_of_genera_using_complex_query():
    # Create a query builder for goat
    qb = sdk.QueryBuilder("taxon")

    # Add filters
    qb.set_taxa(
        ["Eukaryota"], filter_type="tree"
    )  # Filter to Eukaryota and descendants
    qb.set_rank("genus")
    # qb.add_attribute("assembly_span", operator=">=", value="100000000")
    # qb.add_attribute("assembly_span", operator="<=", value="3000000000")
    # qb.add_attribute("assembly_level", operator="=", value="chromosome")
    # qb.add_attribute("bioproject", operator="=", value="prjna533106")
    qb.set_exclude_descendant(["assembly_span"])

    # validate the query
    errors = qb.validate()
    if errors:
        print(f"Validation errors: {errors}")

    # Get count of results
    count = qb.count()
    print(f"Count of genera in Eukaryota matching query: {count}")

    # Get the query YAML
    yaml = qb.to_query_yaml()
    print(f"YAML query:\n{yaml}")


def count_from_yaml_query():
    yaml_query = """
taxa: ["Eukaryota"]
taxon_filter_type: tree
rank: family
attributes:
  - name: assembly_span
    operator: ">="
    value: "100000000"
  - name: assembly_span
    operator: "<="
    value: "2000000000"
  - name: assembly_level
    operator: "="
    value: "chromosome"
exclude_ancestral:
  - assembly_span
"""
    qb = sdk.QueryBuilder("taxon")
    count = qb.count(query_yaml=yaml_query)
    print(f"Count from YAML query: {count}")


def main():
    count_all_taxa()
    count_all_assemblies()
    count_all_taxa_at_rank("species")
    count_all_taxa_at_rank("genus")
    count_all_species_in_chordata_with_2_to_3_gb_assembly_spans()
    count_of_genera_using_complex_query()
    count_from_yaml_query()


if __name__ == "__main__":
    main()
