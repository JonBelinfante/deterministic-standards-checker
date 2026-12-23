// java-kind: library
// A library with two variables in one declaration.

package com.example.lay;

/**
 * Works out the area of a floor.
 */
public final class Lay009TwoVariables {

  /**
   * Works out the area of a floor.
   *
   * @param length the length in metres
   * @param breadth the breadth in metres
   * @return the area in square metres
   */
  public static int calculateArea(int length, int breadth) {
    int width, depth;
    width = length;
    depth = breadth;
    return width * depth;
  }
}
