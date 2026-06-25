#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import goat_sdk as sdk

# Create a query builder for goat
qb = sdk.QueryBuilder("taxon")

# Add filter: genome_size exists
qb.add_attribute("genome_size", operator="exists", value="")

# Build the report configuration
rb = sdk.ReportBuilder("histogram")
rb.set_x("genome_size")
rb.set_rank("species")
rb.set_display({"title": "Genome size", "width": 800})
rb.set_include_plot_spec(True)

# Execute the report
print(qb.to_query_yaml())
print(rb.to_report_yaml())
# print(json.dumps(data, indent=2))
