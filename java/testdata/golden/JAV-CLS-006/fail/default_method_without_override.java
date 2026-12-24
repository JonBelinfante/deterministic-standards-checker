// java-kind: library

package com.example;

interface Shape {
    default double area() {
        return 1.0;
    }
}

public class Square implements Shape {
    public double area() {
        return 2.0;
    }
}
