// java-kind: library

package com.example;

public class Square implements Shape {
    public double area() {
        return 1.0;
    }
}

interface Shape {
    double area();
}
