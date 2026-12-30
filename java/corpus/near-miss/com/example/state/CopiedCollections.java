// java-kind: library
// A library that hands out collections safely: a copy, an unmodifiable view and Set.copyOf.

package com.example.state;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Set;

/**
 * A group of names, labels and tags that callers cannot change.
 */
public final class CopiedCollections {

  private static final List<String> DEFAULT_TAGS = List.of("new", "open");

  private final List<String> names;
  private final List<String> labels = new ArrayList<>();
  private final Set<String> tags = Set.copyOf(DEFAULT_TAGS);

  /**
   * Creates a group.
   *
   * @param names the names, which are shown through an unmodifiable view
   * @param labels the labels, which are copied
   */
  public CopiedCollections(List<String> names, List<String> labels) {
    this.names = Collections.unmodifiableList(names);
    this.labels.addAll(labels);
  }

  /**
   * Gives the names.
   *
   * @return the names, which cannot be changed through the result
   */
  public List<String> getNames() {
    return names;
  }

  /**
   * Gives the labels.
   *
   * @return a copy of the labels
   */
  public List<String> getLabels() {
    return List.copyOf(labels);
  }

  /**
   * Gives the tags.
   *
   * @return the tags, which cannot be changed
   */
  public Set<String> getTags() {
    return tags;
  }
}
