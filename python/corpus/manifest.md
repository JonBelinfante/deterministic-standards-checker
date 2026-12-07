# Corpus manifest

Written by `python3.12 -B -m tools.make_corpus`. Do not edit.

## good

| File | Target | Breaks |
|---|---|---|
| `good/l01_temperature.py` |  |  |
| `good/l02_small_cache.py` |  |  |
| `good/l03_slugs.py` |  |  |
| `good/l04_retry_delays.py` |  |  |
| `good/l05_tokens.py` |  |  |
| `good/l06_money.py` |  |  |
| `good/l07_handlers.py` |  |  |
| `good/l08_ranges.py` |  |  |
| `good/s01_csv_totals.py` |  |  |
| `good/s02_duplicate_lines.py` |  |  |
| `good/s03_json_pretty.py` |  |  |
| `good/s04_word_frequency.py` |  |  |
| `good/s05_rename_plan.py` |  |  |
| `good/s06_checksums.py` |  |  |
| `good/s07_log_filter.py` |  |  |
| `good/s08_environment_report.py` |  |  |
| `good/test_handlers.py` |  |  |
| `good/test_money.py` |  |  |
| `good/test_ranges.py` |  |  |
| `good/test_retry_delays.py` |  |  |
| `good/test_slugs.py` |  |  |
| `good/test_small_cache.py` |  |  |
| `good/test_temperature.py` |  |  |
| `good/test_tokens.py` |  |  |

## near-miss

| File | Target | Breaks |
|---|---|---|
| `near-miss/near_cls_006_a_property_with_work.py` | CLS-006 |  |
| `near-miss/near_data_001_a_named_tuple.py` | DATA-001 |  |
| `near-miss/near_data_006_a_field_with_a_factory.py` | DATA-006 |  |
| `near-miss/near_doc_005_a_generator_that_yields.py` | DOC-005 |  |
| `near-miss/near_doc_008_a_class_with_attributes.py` | DOC-008 |  |
| `near-miss/near_err_001_a_tuple_of_errors.py` | ERR-001 |  |
| `near-miss/near_err_002_a_broad_catch_that_raises_again.py` | ERR-002 |  |
| `near-miss/near_err_004_a_raise_from_none.py` | ERR-004 |  |
| `near-miss/near_flow_004_three_branches_on_a_type.py` | FLOW-004 |  |
| `near-miss/near_flow_009_a_loop_that_breaks.py` | FLOW-009 |  |
| `near-miss/near_flow_013_two_contexts_in_one_with.py` | FLOW-013 |  |
| `near-miss/near_func_005_a_default_of_none.py` | FUNC-005 |  |
| `near-miss/near_func_009_a_flag_after_the_star.py` | FUNC-009 |  |
| `near-miss/near_idiom_001_enumerate_for_the_index.py` | IDIOM-001 |  |
| `near-miss/near_idiom_004_none_by_identity.py` | IDIOM-004 |  |
| `near-miss/near_idiom_005_type_by_identity.py` | IDIOM-005 |  |
| `near-miss/near_idiom_007_keys_for_a_copy.py` | IDIOM-007 |  |
| `near-miss/near_idiom_010_a_time_with_a_zone.py` | IDIOM-010 |  |
| `near-miss/near_io_001_a_binary_file_needs_no_encoding.py` | IO-001 |  |
| `near-miss/near_io_002_a_process_with_a_list.py` | IO-002 |  |
| `near-miss/near_lay_005_a_url_that_is_too_long.py` | LAY-005 |  |
| `near-miss/near_log_005_a_print_in_a_script.py` | LOG-005 |  |
| `near-miss/near_num_001_plain_numbers.py` | NUM-001 |  |
| `near-miss/near_num_002_a_string_twice.py` | NUM-002 |  |
| `near-miss/near_perf_002_a_tuple_for_membership.py` | PERF-002 |  |
| `near-miss/near_perf_003_a_length_that_is_not_zero.py` | PERF-003 |  |
| `near-miss/near_re_002_a_compiled_raw_pattern.py` | RE-002 |  |
| `near-miss/near_re_005_a_long_pattern_that_is_verbose.py` | RE-005 |  |
| `near-miss/near_scope_005_a_closure_with_a_default.py` | SCOPE-005 |  |
| `near-miss/near_scope_008_a_loop_variable_named_underscore.py` | SCOPE-008 |  |
| `near-miss/near_sec_002_a_checksum_not_for_security.py` | SEC-002 |  |
| `near-miss/near_sec_005_a_safe_yaml_load.py` | SEC-005 |  |
| `near-miss/near_sec_006_a_file_name_is_not_a_secret.py` | SEC-006 |  |
| `near-miss/near_sec_006_a_word_that_holds_a_secret_word.py` | SEC-006 |  |
| `near-miss/near_sec_006_an_empty_secret.py` | SEC-006 |  |
| `near-miss/near_sec_010_an_address_that_is_not_all_interfaces.py` | SEC-010 |  |
| `near-miss/near_type_004_an_optional_as_a_union.py` | TYPE-004 |  |
| `near-miss/near_type_005_a_type_alias_statement.py` | TYPE-005 |  |
| `near-miss/test_near_err_009_an_assert_in_a_test.py` | ERR-009 |  |
| `near-miss/test_near_test_001_a_test_that_names_its_error.py` | TEST-001 |  |

## failures

| File | Target | Breaks |
|---|---|---|
| `failures/f_cls_001_annotated_attributes_count.py` | CLS-001 | CLS-001 |
| `failures/f_cls_002_a_nested_class.py` | CLS-002 | CLS-002, NAME-005 |
| `failures/f_cls_003_a_dict.py` | CLS-003 | CLS-003 |
| `failures/f_cls_004_super_with_one_argument.py` | CLS-004 | CLS-004, SCOPE-003 |
| `failures/f_cls_005_eq_in_a_nested_class.py` | CLS-005 | CLS-005 |
| `failures/f_cls_006_a_longer_name.py` | CLS-006 | CLS-006 |
| `failures/f_cls_007_a_dotted_decorator.py` | CLS-007 | CLS-007, DOC-001 |
| `failures/f_cls_008_a_del_method.py` | CLS-008 | CLS-008 |
| `failures/f_cls_009_a_bare_name.py` | CLS-009 | CLS-009 |
| `failures/f_cls_010_a_nested_class.py` | CLS-010 | CLS-010, NAME-005, SCOPE-003 |
| `failures/f_cls_011_a_decorator_that_is_not_total_ordering.py` | CLS-011 | CLS-011 |
| `failures/f_cmt_001_every_line_is_reported.py` | CMT-001 | CMT-001 |
| `failures/f_cmt_002_a_marker_in_lower_case.py` | CMT-002 | CMT-002, NAME-003 |
| `failures/f_cmt_003_another_encoding.py` | CMT-003 | CMT-003, NAME-003 |
| `failures/f_cmt_004_a_banner.py` | CMT-004 | CMT-004 |
| `failures/f_data_001_a_dotted_call.py` | DATA-001 | DATA-001 |
| `failures/f_data_002_a_default_parameter.py` | DATA-002 | DATA-002, DOC-008 |
| `failures/f_data_003_a_method.py` | DATA-003 | DATA-003, NUM-001 |
| `failures/f_data_006_a_decorator_with_a_call.py` | DATA-006 | CLS-003, DATA-006 |
| `failures/f_doc_001_a_class.py` | DOC-001 | DOC-001 |
| `failures/f_doc_002_a_class_docstring.py` | DOC-002 | DOC-002 |
| `failures/f_doc_003_a_class_docstring.py` | DOC-003 | DOC-003 |
| `failures/f_doc_004_a_section_followed_by_text_that_is_not_indented.py` | DOC-004 | DOC-004, DOC-006 |
| `failures/f_doc_005_returns_for_an_async_generator.py` | DOC-005 | DOC-005, DOC-007 |
| `failures/f_doc_006_a_method_that_lists_self.py` | DOC-006 | DOC-006 |
| `failures/f_doc_007_a_method.py` | DOC-007 | DOC-007 |
| `failures/f_doc_008_a_changed_attribute.py` | DOC-008 | DOC-008 |
| `failures/f_dyn_001_at_module_level.py` | DYN-001 | DYN-001 |
| `failures/f_dyn_002_an_alias.py` | DYN-002 | DYN-002 |
| `failures/f_dyn_003_a_name.py` | DYN-003 | DYN-003 |
| `failures/f_dyn_004_in_a_function.py` | DYN-004 | DYN-004 |
| `failures/f_dyn_005_globals.py` | DYN-005 | DYN-005 |
| `failures/f_dyn_006_a_class_that_derives_from_type.py` | DYN-006 | DYN-006 |
| `failures/f_dyn_007_a_frame.py` | DYN-007 | DYN-007 |
| `failures/f_dyn_008_async_get.py` | DYN-008 | DYN-008 |
| `failures/f_err_001_a_bare_except.py` | ERR-001 | ERR-001, LOG-005 |
| `failures/f_err_002_a_raise_in_an_inner_handler.py` | ERR-002 | ERR-002 |
| `failures/f_err_003_a_handler_with_an_ellipsis.py` | ERR-003 | ERR-003 |
| `failures/f_err_004_a_raise_in_a_nested_block.py` | ERR-004 | ERR-004 |
| `failures/f_err_005_a_return_in_a_nested_block.py` | ERR-005 | ERR-005 |
| `failures/f_err_006_an_inner_try_is_judged_on_its_own.py` | ERR-006 | ERR-006, LOG-005 |
| `failures/f_err_007_a_nested_class.py` | ERR-007 | ERR-007 |
| `failures/f_err_008_exit_in_a_helper.py` | ERR-008 | ERR-008 |
| `failures/f_err_009_an_assert.py` | ERR-009 | ERR-009 |
| `failures/f_err_010_a_qualified_builtin.py` | ERR-010 | ERR-010 |
| `failures/f_err_011_a_built_error.py` | ERR-011 | ERR-011 |
| `failures/f_err_012_errno_equal.py` | ERR-012 | ERR-012 |
| `failures/f_flow_001_a_dict_with_two_for.py` | FLOW-001 | FLOW-001, NUM-001 |
| `failures/f_flow_002_in_a_function.py` | FLOW-002 | FLOW-002, LOG-005, NUM-001 |
| `failures/f_flow_003_an_async_loop.py` | FLOW-003 | FLOW-003 |
| `failures/f_flow_004_four_isinstance_branches.py` | FLOW-004 | FLOW-004 |
| `failures/f_flow_005_a_nested_match.py` | FLOW-005 | FLOW-005 |
| `failures/f_flow_006_elif_after_return.py` | FLOW-006 | FLOW-006 |
| `failures/f_flow_007_an_async_for_else.py` | FLOW-007 | FLOW-007, SCOPE-008 |
| `failures/f_flow_008_a_return_is_not_a_break.py` | FLOW-008 | FLOW-008 |
| `failures/f_flow_009_global.py` | FLOW-009 | FLOW-009 |
| `failures/f_flow_010_a_string_in_a_function_after_the_docstring.py` | FLOW-010 | FLOW-010 |
| `failures/f_flow_011_an_if_in_a_loop.py` | FLOW-011 | FLOW-011 |
| `failures/f_flow_012_false_then_true.py` | FLOW-012 | FLOW-012 |
| `failures/f_flow_013_a_mixed_with.py` | FLOW-013 | FLOW-013 |
| `failures/f_flow_014_only_a_return.py` | FLOW-014 | FLOW-014 |
| `failures/f_flow_015_two_calls.py` | FLOW-015 | FLOW-015 |
| `failures/f_func_001_an_async_function.py` | FUNC-001 | FUNC-001 |
| `failures/f_func_002_41_lines.py` | FUNC-002 | FUNC-002 |
| `failures/f_func_003_an_async_function.py` | FUNC-003 | FUNC-003, LAY-005 |
| `failures/f_func_004_depth_4.py` | FUNC-004 | FUNC-004 |
| `failures/f_func_005_a_dict.py` | FUNC-005 | FUNC-005 |
| `failures/f_func_006_an_async_inner_function.py` | FUNC-006 | FUNC-006 |
| `failures/f_func_007_a_lambda_in_a_class.py` | FUNC-007 | FUNC-007 |
| `failures/f_func_008_a_method.py` | FUNC-008 | FUNC-008, NUM-001 |
| `failures/f_func_009_a_boolean_annotation.py` | FUNC-009 | FUNC-009 |
| `failures/f_func_010_a_dotted_call.py` | FUNC-010 | FUNC-010 |
| `failures/f_func_011_a_bare_return_last.py` | FUNC-011 | FUNC-011 |
| `failures/f_hdr_001_test_with_a_shebang.py` | HDR-001 | HDR-001, NAME-007 |
| `failures/f_hdr_002_empty_library.py` | HDR-002 | HDR-002, STRUCT-006 |
| `failures/f_hdr_003_a_question.py` | HDR-003 | DOC-002, HDR-003, STRUCT-006 |
| `failures/f_hdr_004_no_colons.py` | HDR-004 | HDR-004, STRUCT-003 |
| `failures/f_hdr_005_fmt_off.py` | HDR-005 | HDR-005, NAME-003 |
| `failures/f_idiom_001_a_comprehension.py` | IDIOM-001 | IDIOM-001 |
| `failures/f_idiom_002_a_format_call.py` | IDIOM-002 | IDIOM-002 |
| `failures/f_idiom_003_a_call.py` | IDIOM-003 | IDIOM-003 |
| `failures/f_idiom_004_equals_false.py` | IDIOM-004 | IDIOM-004 |
| `failures/f_idiom_005_type_equals.py` | IDIOM-005 | IDIOM-005 |
| `failures/f_idiom_006_filter_with_a_lambda.py` | IDIOM-006 | IDIOM-006 |
| `failures/f_idiom_007_a_comprehension_over_keys.py` | IDIOM-007 | IDIOM-007 |
| `failures/f_idiom_008_an_attribute_table.py` | IDIOM-008 | IDIOM-008 |
| `failures/f_idiom_009_a_connection.py` | IDIOM-009 | IDIOM-009 |
| `failures/f_idiom_010_now_with_no_zone.py` | IDIOM-010 | IDIOM-010 |
| `failures/f_idiom_011_an_expression_in_the_middle.py` | IDIOM-011 | IDIOM-011 |
| `failures/f_idiom_012_in_an_if.py` | IDIOM-012 | IDIOM-012 |
| `failures/f_idiom_013_a_middle_slice.py` | IDIOM-013 | IDIOM-013 |
| `failures/f_idiom_014_is_a_dict.py` | IDIOM-014 | IDIOM-014 |
| `failures/f_idiom_015_repr_in_a_field.py` | IDIOM-015 | IDIOM-015, LAY-011 |
| `failures/f_idiom_016_dict_with_no_argument.py` | IDIOM-016 | IDIOM-016 |
| `failures/f_idiom_017_a_comprehension.py` | IDIOM-017 | IDIOM-017 |
| `failures/f_imp_001_a_wildcard.py` | IMP-001 | IMP-001 |
| `failures/f_imp_002_a_module_after_the_dot.py` | IMP-002 | IMP-002, SCOPE-001 |
| `failures/f_imp_003_in_a_function.py` | IMP-003 | IMP-003 |
| `failures/f_imp_004_a_blank_line_inside_a_group.py` | IMP-004 | IMP-004, SCOPE-001 |
| `failures/f_imp_005_three_modules.py` | IMP-005 | IMP-005, SCOPE-001 |
| `failures/f_imp_006_a_banned_module_with_an_alias.py` | IMP-006 | IMP-006, SCOPE-001 |
| `failures/f_imp_007_a_function.py` | IMP-007 | IMP-007 |
| `failures/f_imp_008_a_from_import_that_is_called.py` | IMP-008 | IMP-008 |
| `failures/f_io_001_write_text_with_no_encoding.py` | IO-001 | IO-001 |
| `failures/f_io_002_a_string_sum.py` | IO-002 | IO-002 |
| `failures/f_io_003_an_alias.py` | IO-003 | IO-003 |
| `failures/f_io_004_an_imported_system.py` | IO-004 | IO-004 |
| `failures/f_io_005_an_alias.py` | IO-005 | IO-005 |
| `failures/f_io_006_input_with_a_prompt.py` | IO-006 | IO-006 |
| `failures/f_lay_001_byte_order_mark.py` | LAY-001 | HDR-002, LAY-001, STRUCT-006 |
| `failures/f_lay_002_lone_cr.py` | LAY-002 | LAY-002, NAME-003, NAME-005, STRUCT-009 |
| `failures/f_lay_003_a_tab_in_a_continuation_line.py` | LAY-003 | LAY-003, NAME-003 |
| `failures/f_lay_004_only_newlines.py` | LAY-004 | LAY-004 |
| `failures/f_lay_005_a_string_with_spaces.py` | LAY-005 | LAY-005 |
| `failures/f_lay_006_a_test_comment.py` | LAY-006 | LAY-006 |
| `failures/f_lay_007_a_bidi_character_in_a_comment.py` | LAY-007 | LAY-007 |
| `failures/f_lay_008_each_line_is_reported.py` | LAY-008 | LAY-008 |
| `failures/f_lay_009_a_finally_with_a_body.py` | LAY-009 | LAY-009, STRUCT-004 |
| `failures/f_lay_010_a_continued_after_a_string.py` | LAY-010 | LAY-010, NAME-003 |
| `failures/f_lay_011_a_bytes_with_single_quotes.py` | LAY-011 | LAY-011, NAME-003 |
| `failures/f_lay_012_a_starred_target.py` | LAY-012 | LAY-012, SCOPE-003 |
| `failures/f_lay_013_a_return_of_a_name.py` | LAY-013 | LAY-013, NAME-005 |
| `failures/f_log_001_a_logger_from_an_imported_name.py` | LOG-001 | LOG-001 |
| `failures/f_log_002_critical_on_the_root.py` | LOG-002 | LOG-002 |
| `failures/f_log_003_a_long_concatenation.py` | LOG-003 | LOG-003 |
| `failures/f_log_004_a_handler_in_a_helper.py` | LOG-004 | HDR-001, HDR-004, LOG-004, STRUCT-003 |
| `failures/f_log_005_print_in_a_function.py` | LOG-005 | LOG-005 |
| `failures/f_log_006_an_inner_handler_is_judged_on_its_own.py` | LOG-006 | LOG-001, LOG-006 |
| `failures/f_name_001_a_camel_case_function.py` | NAME-001 | NAME-001 |
| `failures/f_name_002_a_camel_case_class.py` | NAME-002 | NAME-002 |
| `failures/f_name_003_a_boolean.py` | NAME-003 | NAME-003 |
| `failures/f_name_004_a_function.py` | NAME-004 | NAME-004 |
| `failures/f_name_005_a_class.py` | NAME-005 | NAME-005 |
| `failures/f_name_006/json.py` | NAME-006 | NAME-006 |
| `failures/f_name_007_checks.py` | NAME-007 | NAME-007 |
| `failures/f_name_008_a_class_getitem_without_cls.py` | NAME-008 | NAME-005, NAME-008 |
| `failures/f_name_009/bad-name.py` | NAME-009 | NAME-009 |
| `failures/f_name_010_a_convention_that_is_not_listed.py` | NAME-010 | NAME-010 |
| `failures/f_name_011_a_mangled_attribute_on_another_object.py` | NAME-011 | NAME-011 |
| `failures/f_num_001_a_class_constant.py` | NUM-001 | NUM-001 |
| `failures/f_num_002_in_functions.py` | NUM-002 | NUM-002 |
| `failures/f_perf_001_reversed_order.py` | PERF-001 | PERF-001 |
| `failures/f_perf_002_a_negative_member.py` | PERF-002 | PERF-002 |
| `failures/f_perf_003_a_bare_length.py` | PERF-003 | PERF-003 |
| `failures/f_perf_004_all_of_a_comprehension.py` | PERF-004 | PERF-004 |
| `failures/f_perf_005_a_comprehension_over_a_list.py` | PERF-005 | PERF-005 |
| `failures/f_perf_006_a_conversion_added.py` | PERF-006 | PERF-006 |
| `failures/f_re_001_a_call_in_the_handler.py` | RE-001 | RE-001, RE-003 |
| `failures/f_re_002_a_bytes_string.py` | RE-002 | RE-002 |
| `failures/f_re_003_a_compile_in_a_function.py` | RE-003 | RE-003 |
| `failures/f_re_004_a_bad_repeat.py` | RE-004 | RE-004 |
| `failures/f_re_005_a_long_bytes_pattern.py` | RE-005 | RE-005 |
| `failures/f_re_006_a_constant.py` | RE-006 | RE-006 |
| `failures/f_scope_001_an_unused_alias.py` | SCOPE-001 | SCOPE-001 |
| `failures/f_scope_002_an_unused_annotated_name.py` | SCOPE-002 | SCOPE-002 |
| `failures/f_scope_003_a_misspelt_name.py` | SCOPE-003 | SCOPE-003 |
| `failures/f_scope_004_a_function_twice.py` | SCOPE-004 | SCOPE-004 |
| `failures/f_scope_005_a_function_in_a_loop.py` | SCOPE-005 | SCOPE-005 |
| `failures/f_scope_007_a_part_of_a_tuple.py` | SCOPE-007 | LOG-005, SCOPE-007 |
| `failures/f_scope_008_an_unused_part.py` | SCOPE-008 | LOG-005, SCOPE-008 |
| `failures/f_sec_001_an_alias.py` | SEC-001 | SEC-001 |
| `failures/f_sec_002_an_imported_md5.py` | SEC-002 | SEC-002 |
| `failures/f_sec_003_an_imported_mktemp.py` | SEC-003 | SEC-003 |
| `failures/f_sec_005_a_positional_full_loader.py` | SEC-005 | SEC-005 |
| `failures/f_sec_006_a_cache_key.py` | SEC-006 | SEC-006 |
| `failures/f_sec_007_an_imported_function.py` | SEC-007 | SEC-007 |
| `failures/f_sec_008_a_breakpoint.py` | SEC-008 | SEC-008 |
| `failures/f_sec_009_a_long_sum.py` | SEC-009 | SEC-009 |
| `failures/f_sec_010_a_comparison.py` | SEC-010 | SEC-010 |
| `failures/f_sec_011_a_file_in_tmp.py` | SEC-011 | SEC-011 |
| `failures/f_struct_001_syntax_error.py` | STRUCT-001 | STRUCT-001 |
| `failures/f_struct_002_all_three_forms.py` | STRUCT-002 | STRUCT-002 |
| `failures/f_struct_003_exit_with_a_number.py` | STRUCT-003 | DOC-001, HDR-002, STRUCT-003 |
| `failures/f_struct_004_a_guard.py` | STRUCT-004 | STRUCT-004 |
| `failures/f_struct_005_501_lines.py` | STRUCT-005 | STRUCT-005 |
| `failures/f_struct_006_a_later_entry_is_not_defined.py` | STRUCT-006 | NAME-003, SCOPE-004, STRUCT-006 |
| `failures/f_struct_007_a_dunder_after_the_code.py` | STRUCT-007 | STRUCT-007 |
| `failures/f_struct_008_a_call.py` | STRUCT-008 | DOC-001, HDR-002, STRUCT-008 |
| `failures/f_struct_009_line_3.py` | STRUCT-009 | STRUCT-009 |
| `failures/f_type_001_a_keyword_arguments.py` | TYPE-001 | TYPE-001 |
| `failures/f_type_002_a_method_without_one.py` | TYPE-002 | TYPE-002 |
| `failures/f_type_003_typing_any.py` | TYPE-003 | TYPE-003 |
| `failures/f_type_004_a_dotted_typing_name.py` | TYPE-004 | TYPE-004 |
| `failures/f_type_005_a_dotted_type_variable.py` | TYPE-005 | TYPE-005 |
| `failures/f_type_006_a_later_name_and_an_unknown_one.py` | TYPE-006 | TYPE-006 |
| `failures/f_type_007_a_signature_type_comment.py` | TYPE-007 | TYPE-007 |
| `failures/f_type_008_a_generic.py` | TYPE-008 | TYPE-008 |
| `failures/f_type_009_a_bare_callable.py` | TYPE-009 | TYPE-009 |
| `failures/test_f_test_001_a_match_on_another_keyword.py` | TEST-001 | TEST-001 |

## poor

| File | Target | Breaks |
|---|---|---|
| `poor/poor_01_totals.py` |  | DOC-001, IDIOM-001, IDIOM-004, IMP-005, LAY-009, NAME-005, SCOPE-001, STRUCT-009 |
| `poor/poor_02_report.py` |  | DOC-001, FUNC-005, FUNC-009, HDR-002, IDIOM-002, IDIOM-004, IDIOM-007, IDIOM-009, IMP-005, IO-001, LOG-005, NAME-005, SCOPE-001, STRUCT-006, TYPE-001, TYPE-002 |
| `poor/poor_03_parser.py` |  | DOC-001, DOC-002, DOC-008, ERR-001, ERR-003, HDR-003, NAME-002, RE-001, RE-003, STRUCT-006, TYPE-001, TYPE-002 |
| `poor/poor_04_server.py` |  | DOC-001, HDR-002, IDIOM-009, IMP-005, IO-002, IO-003, NAME-005, NUM-001, SEC-002, SEC-006, SEC-010, STRUCT-003, STRUCT-008, TYPE-002 |
| `poor/poor_05_helpers.py` |  | DOC-001, DYN-001, FLOW-009, FLOW-011, FUNC-003, FUNC-004, FUNC-007, HDR-002, IDIOM-006, IMP-001, NAME-005, SCOPE-002, STRUCT-006, TYPE-001, TYPE-002 |
| `poor/poor_06_test_values.py` |  | DOC-001, NAME-007, TEST-001 |
| `poor/poor_07_cache.py` |  | DOC-001, HDR-002, IDIOM-007, NAME-003, NUM-001, STRUCT-006, TYPE-001, TYPE-002 |
| `poor/poor_08_config.py` |  | DOC-001, HDR-002, IDIOM-003, IDIOM-009, IMP-005, IMP-006, IO-001, SEC-003, SEC-005, SEC-011, STRUCT-006, TYPE-001, TYPE-002 |

## legacy

| File | Target | Breaks |
|---|---|---|
| `legacy/legacy_01_percent.py` |  | DOC-006, DOC-007, IDIOM-002, TYPE-001, TYPE-002 |
| `legacy/legacy_02_paths.py` |  | DOC-006, DOC-007, FLOW-003, IDIOM-003, LAY-005, TYPE-001, TYPE-002 |
| `legacy/legacy_03_typing.py` |  | DOC-006, DOC-007, LAY-005, TYPE-004, TYPE-008 |
| `legacy/legacy_04_object.py` |  | DOC-008, IDIOM-002, NAME-005, TYPE-001, TYPE-002 |
| `legacy/legacy_05_files.py` |  | DOC-006, DOC-007, IDIOM-009, IO-001, NAME-005, TYPE-001, TYPE-002 |
| `legacy/legacy_06_assert.py` |  | DOC-006, DOC-007, ERR-009, IDIOM-005, NAME-005, TYPE-001, TYPE-002 |
| `legacy/legacy_07_main.py` |  | DOC-001, HDR-004, IDIOM-002, STRUCT-003, TYPE-002 |
| `legacy/legacy_08_class.py` |  | CLS-003, DOC-006, DOC-007, ERR-010, PERF-003, TYPE-001, TYPE-002 |

