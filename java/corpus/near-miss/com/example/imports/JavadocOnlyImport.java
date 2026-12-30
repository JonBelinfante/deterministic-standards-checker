// java-kind: library
// A library with imports that only the Javadoc uses.

package com.example.imports;

import java.time.Duration;
import java.util.Iterator;
import java.util.List;
import java.util.NoSuchElementException;

/**
 * Finds the first item of a list.
 *
 * <p>The order is the one of {@link Iterator}. The list may come from a cache that keeps its
 * items for a {@linkplain Duration time}, but this class does not look at the time.
 */
public final class JavadocOnlyImport {

  /**
   * Gives the first item.
   *
   * @param items the items, in order
   * @return the first item
   * @throws NoSuchElementException if the list is empty
   */
  public static String getFirstItem(List<String> items) {
    return items.getFirst();
  }

  /**
   * Tells whether a list has an item to give.
   *
   * @param items the items, in order
   * @return true if the list is not empty
   */
  public static boolean hasItem(List<String> items) {
    return !items.isEmpty();
  }
}
