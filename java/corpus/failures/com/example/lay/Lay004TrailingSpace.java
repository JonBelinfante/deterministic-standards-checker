// java-kind: library
// A library whose file ends with a blank line, so it ends with two newlines.

package com.example.lay;

/**
 * Works out the perimeter of rectangles.
 */
public final class Lay004TrailingSpace {

  /**
   * Works out the perimeter of a rectangle.
   *
   * @param width the width
   * @param height the height
   * @return the perimeter
   */
  public static int calculatePerimeter(int width, int height) {
    int sum = width + height;
    return sum * 2;
  }
}

