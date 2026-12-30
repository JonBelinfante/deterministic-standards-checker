// java-kind: library

package com.example;

interface Shape {
    double scale(int factor);
}

public class Square implements Shape {
    public double scale(int amount) {
        return amount;
    }
}
