// java-kind: library
// A library whose class Javadoc has an author tag.

package com.example.doc;

/**
 * Converts lengths between units.
 *
 * @author Sam Price
 */
public final class Doc006AuthorTag {

  private static final double METRES_PER_MILE = 1609.344;

  /**
   * Converts miles to metres.
   *
   * @param miles the length in miles
   * @return the length in metres
   */
  public static double convertToMetres(double miles) {
    return miles * METRES_PER_MILE;
  }
}
