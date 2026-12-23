// java-kind: library
// Comfort reference file: a sealed interface with three records, and a pattern switch that
// covers every permitted type and so has no default arm.

package com.example.comfort;

/**
 * A plane shape that has an area.
 */
public sealed interface Shape permits Shape.Circle, Shape.Rectangle, Shape.Triangle {

  /**
   * Calculates the area of the shape.
   *
   * @return the area in square units
   */
  double calculateArea();

  /**
   * Describes a shape in words.
   *
   * @param shape the shape to describe
   * @return a short phrase that names the shape and gives its size
   */
  static String describe(Shape shape) {
    return switch (shape) {
      case Circle circle -> "a circle of radius " + circle.radius();
      case Rectangle rectangle ->
          "a rectangle of " + rectangle.width() + " by " + rectangle.height();
      case Triangle triangle -> "a triangle of base " + triangle.base();
    };
  }

  /**
   * A circle.
   *
   * @param radius the distance from the centre to the edge
   */
  record Circle(double radius) implements Shape {

    @Override
    public double calculateArea() {
      return Math.PI * radius * radius;
    }
  }

  /**
   * A rectangle.
   *
   * @param width the length of the sides across
   * @param height the length of the sides up
   */
  record Rectangle(double width, double height) implements Shape {

    @Override
    public double calculateArea() {
      return width * height;
    }
  }

  /**
   * A triangle.
   *
   * @param base the length of the base
   * @param height the height above the base
   */
  record Triangle(double base, double height) implements Shape {

    @Override
    public double calculateArea() {
      return base * height / 2;
    }
  }
}
