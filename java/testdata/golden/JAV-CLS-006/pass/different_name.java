// java-kind: library

package com.example;

interface Shape {
    double area();
}

public class Square implements Shape {
    @Override
    public double area() {
        return 1.0;
    }

    public double perimeter() {
        return 4.0;
    }
}
