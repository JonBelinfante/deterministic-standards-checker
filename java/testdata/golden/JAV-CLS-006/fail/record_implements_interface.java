// java-kind: library

package com.example;

interface Shape {
    double area();
}

public record RecordImplementsInterface(int side) implements Shape {
    public double area() {
        return 1.0;
    }
}
