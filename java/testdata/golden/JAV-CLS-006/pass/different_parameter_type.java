// java-kind: library

package com.example;

interface Shape {
    double scale(int factor);
}

public class Square implements Shape {
    @Override
    public double scale(int factor) {
        return factor;
    }

    public double scale(String factor) {
        return 1.0;
    }
}
