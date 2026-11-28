"""Tests of the text a shell command carries inside it: quotes, here-documents, substitutions.

``guard_embedded`` only finds the text; ``guard_shell`` decides what runs it (design D3 of
fix-lead-commands).
"""

from guard_embedded import quote_states, split_here_documents, substitutions

# --- quote_states -----------------------------------------------------------------


def test_each_character_has_its_quote_and_one_more_entry_follows() -> None:
    assert quote_states("a'b'c") == ["", "", "'", "'", "", ""]
    assert quote_states('x"y"') == ["", "", '"', '"', ""]
    assert quote_states("") == [""]


def test_a_backslash_escapes_a_quote_outside_single_quotes() -> None:
    assert quote_states(r"\"a") == ["", "", "", ""]
    assert quote_states(r'"a\"b"') == ["", '"', '"', '"', '"', '"', ""]


def test_a_backslash_is_plain_text_inside_single_quotes() -> None:
    assert quote_states("'a\\'b") == ["", "'", "'", "'", "", ""]


def test_an_open_quote_is_reported_at_the_end_and_can_be_carried_in() -> None:
    assert quote_states("echo 'it")[-1] == "'"
    assert quote_states('say "hi')[-1] == '"'
    assert quote_states("abc'", "'") == ["'", "'", "'", "'", ""]
    assert quote_states("a'", '"') == ['"', '"', '"']


def test_the_other_quote_inside_a_quote_is_plain_text() -> None:
    assert quote_states('"it\'s"') == ["", '"', '"', '"', '"', '"', ""]


# --- split_here_documents ---------------------------------------------------------


def test_a_command_without_a_here_document_is_returned_whole() -> None:
    assert split_here_documents("tq list\necho x") == ("tq list\necho x", [])


def test_the_body_is_taken_out_and_the_line_after_it_is_kept() -> None:
    command = "cat > n.md <<EOF\ntq add milk\nline two\nEOF\ntq list"
    assert split_here_documents(command) == (
        "cat > n.md <<EOF\ntq list",
        [("cat > n.md <<EOF", "tq add milk\nline two", False)],
    )


def test_a_quoted_marker_word_opens_a_body_and_marks_it_quoted() -> None:
    for marker in ("'EOF'", '"EOF"'):
        command = f"bash <<{marker}\ntq list\nEOF"
        assert split_here_documents(command) == (
            f"bash <<{marker}",
            [(f"bash <<{marker}", "tq list", True)],
        )


def test_an_unquoted_marker_word_marks_its_body_not_quoted() -> None:
    for marker in ("EOF", "-EOF"):
        command = f"bash <<{marker}\ntq list\nEOF"
        assert split_here_documents(command)[1] == [(f"bash <<{marker}", "tq list", False)]


def test_a_dash_marker_lets_the_closing_line_start_with_tabs() -> None:
    command = "cat <<-EOF\n\ttq list\n\tEOF\necho done"
    assert split_here_documents(command) == (
        "cat <<-EOF\necho done",
        [("cat <<-EOF", "\ttq list", False)],
    )


def test_a_quoted_dash_marker_is_quoted() -> None:
    command = "cat <<-'EOF'\n\ttq list\n\tEOF\necho done"
    assert split_here_documents(command) == (
        "cat <<-'EOF'\necho done",
        [("cat <<-'EOF'", "\ttq list", True)],
    )


def test_without_a_dash_the_closing_line_must_be_the_bare_word() -> None:
    command = "cat <<EOF\ntq list\n\tEOF\nEOF\necho done"
    assert split_here_documents(command) == (
        "cat <<EOF\necho done",
        [("cat <<EOF", "tq list\n\tEOF", False)],
    )


def test_a_body_with_no_closing_line_runs_to_the_end() -> None:
    assert split_here_documents("cat <<EOF\ntq list\nmore") == (
        "cat <<EOF",
        [("cat <<EOF", "tq list\nmore", False)],
    )


def test_a_here_string_opens_nothing() -> None:
    command = "cat <<< word\ntq list"
    assert split_here_documents(command) == (command, [])


def test_a_marker_inside_quotes_opens_nothing() -> None:
    command = 'echo "a <<EOF"\ntq list'
    assert split_here_documents(command) == (command, [])
    assert split_here_documents("echo 'a <<EOF'\ntq list") == ("echo 'a <<EOF'\ntq list", [])


def test_a_quote_left_open_by_a_line_hides_a_marker_on_the_next_line() -> None:
    command = 'echo "start\ncat <<EOF\nend"'
    assert split_here_documents(command) == (command, [])


def test_two_markers_on_one_line_take_two_bodies_in_order() -> None:
    command = "cat <<A <<B\none\nA\ntwo\nB\nafter"
    assert split_here_documents(command) == (
        "cat <<A <<B\nafter",
        [("cat <<A <<B", "one", False), ("cat <<A <<B", "two", False)],
    )


def test_each_of_two_markers_on_one_line_has_its_own_quoted_flag() -> None:
    command = "cat <<A <<'B'\none\nA\ntwo\nB"
    assert split_here_documents(command)[1] == [
        ("cat <<A <<'B'", "one", False),
        ("cat <<A <<'B'", "two", True),
    ]


# --- substitutions ----------------------------------------------------------------


def test_text_without_a_substitution_gives_none() -> None:
    assert substitutions("echo tq list") == []
    assert substitutions("") == []


def test_a_dollar_parenthesis_span_is_found_inside_double_quotes() -> None:
    assert substitutions('echo "$(tq list)" and $(date)') == ["tq list", "date"]


def test_nested_parentheses_are_balanced() -> None:
    assert substitutions("echo $( (tq list) )") == [" (tq list) "]
    assert substitutions("a $(b $(c) d) e") == ["b $(c) d"]


def test_a_substitution_that_never_closes_runs_to_the_end() -> None:
    assert substitutions('echo "$(tq list"') == ['tq list"']
    assert substitutions("x $(a (b)") == ["a (b)"]


def test_a_backtick_span_is_found_and_an_unclosed_one_runs_to_the_end() -> None:
    assert substitutions("echo `tq list` x") == ["tq list"]
    assert substitutions('echo "`tq list"') == ['tq list"']


def test_an_escaped_backtick_is_text() -> None:
    assert substitutions(r"echo \`tq list\`") == []


def test_without_quotes_a_substitution_after_an_apostrophe_is_found() -> None:
    assert substitutions("It's done: $(tq list)", quotes=False) == ["tq list"]
    assert substitutions("It's `tq list`", quotes=False) == ["tq list"]


def test_without_quotes_single_quoted_text_still_holds_a_substitution() -> None:
    assert substitutions("echo '$(tq list)' '`date`'", quotes=False) == ["tq list", "date"]


def test_without_quotes_an_escaped_substitution_is_still_text() -> None:
    assert substitutions("It's \\$(tq list)", quotes=False) == []
    assert substitutions(r"It's \`tq list\`", quotes=False) == []


def test_with_quotes_by_default_an_apostrophe_hides_what_follows() -> None:
    assert substitutions("It's $(tq list)") == []
    assert substitutions("It's $(tq list)", quotes=True) == []
    assert substitutions("echo '$(tq list)' $(date)", quotes=True) == ["date"]


def test_single_quoted_text_holds_no_substitution() -> None:
    assert substitutions("echo '$(tq list)' '`tq list`'") == []
    assert substitutions("echo '$(a)' $(b)") == ["b"]
