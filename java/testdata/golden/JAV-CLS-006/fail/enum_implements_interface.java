// java-kind: library

package com.example;

interface Shape {
    double area();
}

public enum EnumImplementsInterface implements Shape {
    ONLY;

    public double area() {
        return 1.0;
    }
}
