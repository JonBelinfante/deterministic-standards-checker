// java-kind: library
// A library with a parameter that is a single letter.

package com.example.name;

/**
 * Works out the areas and volumes of squares and cubes.
 */
public final class Name009SingleLetterParameter {

  /**
   * Works out the area of a square.
   *
   * @param x the length of a side
   * @return the area
   */
  public static int calculateArea(int x) {
    return x * x;
  }

  /**
   * Works out the volume of a cube.
   *
   * @param side the length of an edge
   * @return the volume
   */
  public static int calculateVolume(int side) {
    return side * side * side;
  }
}
