// java-kind: library

package com.example;

interface Shape {
    double area();
    double scale(int factor);
}

public class Square implements Shape {
    public double area() {
        return 1.0;
    }

    public double scale(int factor) {
        return factor;
    }
}
