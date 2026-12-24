// java-kind: library

package com.example;

interface Shape {
    double area();
}

interface Sized {
    double area();
}

public class Square implements Shape, Sized {
    public double area() {
        return 1.0;
    }
}
