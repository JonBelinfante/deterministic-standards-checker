// java-kind: library

package com.example;

public class Outer {
    interface Shape {
        double area();
    }

    static class Square implements Shape {
        public double area() {
            return 1.0;
        }
    }
}
