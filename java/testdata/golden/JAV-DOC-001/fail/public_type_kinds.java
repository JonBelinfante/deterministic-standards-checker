// java-kind: library

package com.example;

/** Holder. */
public class PublicTypeKinds {
    public interface Shape {
    }

    public enum Colour {
        RED
    }

    public record Point(int x, int y) {
    }

    public @interface Marker {
    }
}
