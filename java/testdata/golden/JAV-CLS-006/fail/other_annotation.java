// java-kind: library

package com.example;

interface Shape {
    double area();
}

public class Square implements Shape {
    @Deprecated
    public double area() {
        return 1.0;
    }
}
