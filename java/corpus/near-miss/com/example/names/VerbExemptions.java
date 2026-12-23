// java-kind: library
// A library whose methods have names that do not start with a verb, and are not findings.

package com.example.names;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;

/**
 * A titled list of items that can be walked and built step by step.
 *
 * @param title the title, shown in capitals by {@link #title()}
 * @param items the items, in order
 */
public record VerbExemptions(String title, List<String> items) implements Iterable<String> {

  /**
   * Gives the title in capitals.
   *
   * @return the title in upper case
   */
  public String title() {
    return title.toUpperCase(Locale.ROOT);
  }

  @Override
  public Iterator<String> iterator() {
    return items.iterator();
  }

  /**
   * Gives the text shown when a button is clicked.
   *
   * @param button the name of the button
   * @return the title and the button
   */
  public String onClick(String button) {
    return title + ": " + button;
  }

  /**
   * Starts a builder.
   *
   * @return a new, empty builder
   */
  public static ItemsBuilder newBuilder() {
    return new ItemsBuilder();
  }

  /** Builds a titled list one item at a time. */
  public static final class ItemsBuilder {

    private String heading = "";
    private final List<String> entries = new ArrayList<>();

    /**
     * Sets the title.
     *
     * @param value the title
     * @return this builder
     */
    public ItemsBuilder title(String value) {
      this.heading = value;
      return this;
    }

    /**
     * Adds an item.
     *
     * @param value the item
     * @return this builder
     */
    public ItemsBuilder item(String value) {
      entries.add(value);
      return this;
    }

    /**
     * Makes the titled list.
     *
     * @return the list, with a copy of the items
     */
    public VerbExemptions build() {
      return new VerbExemptions(heading, List.copyOf(entries));
    }
  }
}
