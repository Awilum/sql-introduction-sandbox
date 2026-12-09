"""Tests for bundled topic and example discovery."""

from __future__ import annotations

import pytest

from sql_intro_sandbox.examples import (
    ExamplesError,
    load_examples,
    load_topics,
    primary_statement,
    split_statements,
    topic_script,
)

EXPECTED_TOPICS = [
    ("01-select", "SELECT", 4),
    ("02-sorting", "Sorting", 3),
    ("03-filtering", "Filtering", 5),
    ("04-aliases", "Aliases", 2),
    ("05-grouping", "Grouping", 7),
    ("06-aggregate-functions", "Aggregate Functions", 5),
]


def test_topics_are_discovered(settings):
    topics = load_topics(settings.examples_dir)
    assert [(topic.slug, topic.name, topic.count) for topic in topics] == EXPECTED_TOPICS
    assert sum(topic.count for topic in topics) == 26


def test_every_example_has_metadata(settings):
    for example in load_examples(settings.examples_dir):
        assert example.id
        assert example.title
        assert example.description
        assert example.objective
        assert example.expected
        assert example.topic_name
        assert example.chapter
        assert example.level in {"beginner", "intermediate"}
        assert example.sql.strip()


def test_example_ids_are_unique(settings):
    ids = [example.id for example in load_examples(settings.examples_dir)]
    assert len(ids) == len(set(ids))
    assert "select-all-players" in ids


def test_example_sql_is_one_statement(settings):
    for example in load_examples(settings.examples_dir):
        statements = split_statements(example.sql)
        assert len(statements) == 1, example.id
        assert primary_statement(example) == statements[0]


def test_chapter_and_level_fall_back_to_the_topic(settings):
    example = next(item for item in load_examples(settings.examples_dir) if item.id == "group-having-ordered")
    assert example.chapter == "08-grouping-data"
    assert example.level == "intermediate"


def test_comments_inside_a_query_are_preserved(tmp_path):
    (tmp_path / "01-select.sql").write_text(
        "-- topic: SELECT\n"
        "-- chapter: 04-querying-data\n"
        "\n"
        "-- example: commented\n"
        "-- title: Commented query\n"
        "SELECT nickname\n"
        "-- keep this comment\n"
        "FROM players;\n",
        encoding="utf-8",
    )
    example = load_topics(tmp_path)[0].examples[0]
    assert "-- keep this comment" in example.sql
    assert example.title == "Commented query"


def test_strings_with_semicolons_are_not_split():
    script = """
-- a comment with ; inside
SELECT 'a;b' AS value;
-- another comment
SELECT 2;
"""
    statements = split_statements(script)
    assert len(statements) == 2
    assert statements[0].endswith("SELECT 'a;b' AS value")
    assert statements[1].endswith("SELECT 2")


def test_comment_only_text_has_no_statements():
    assert split_statements("-- only comments\n-- nothing to run") == []


def test_example_without_sql_is_skipped(tmp_path):
    (tmp_path / "01-select.sql").write_text(
        "-- topic: SELECT\n"
        "-- example: empty\n"
        "-- title: Empty\n"
        "-- example: real\n"
        "-- title: Real\n"
        "SELECT 1;\n",
        encoding="utf-8",
    )
    topic = load_topics(tmp_path)[0]
    assert [example.id for example in topic.examples] == ["real"]


def test_missing_examples_directory_raises(tmp_path):
    with pytest.raises(ExamplesError, match="Examples directory not found"):
        load_topics(tmp_path / "missing")


def test_only_sql_files_are_discovered(tmp_path):
    (tmp_path / "01-good.sql").write_text(
        "-- topic: Good\n-- example: one\n-- title: One\nSELECT 1;\n", encoding="utf-8"
    )
    (tmp_path / "notes.txt").write_text("not an example", encoding="utf-8")
    topics = load_topics(tmp_path)
    assert len(topics) == 1
    assert topics[0].examples[0].title == "One"


def test_topic_script_keeps_example_order_and_titles(settings):
    topic = next(item for item in load_topics(settings.examples_dir) if item.slug == "02-sorting")
    script = topic_script(topic)
    positions = [script.index(example.title) for example in topic.examples]
    assert positions == sorted(positions)
    for example in topic.examples:
        assert primary_statement(example) in script
    # A commented script for the editor; nothing runs by itself.
    assert script.startswith("-- Sorting")
    assert script.count(";") >= len(topic.examples)
