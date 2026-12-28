// java-kind: library
// A library with @Override on the same line as the method it marks.

package com.example.ann;

/**
 * A rectangular room.
 */
public final class Ann001AnnotationOnSignatureLine {

  private final int width;
  private final int length;

  /**
   * Creates a room.
   *
   * @param width the width, in metres
   * @param length the length, in metres
   */
  public Ann001AnnotationOnSignatureLine(int width, int length) {
    this.width = width;
    this.length = length;
  }

  /**
   * Calculates the area of the floor.
   *
   * @return the area, in square metres
   */
  public int calculateArea() {
    return width * length;
  }

  @Override public String toString() {
    return width + " by " + length;
  }
}
