// java-kind: library

package com.example;

interface Shape {
    double area();
}

public class ExternalSuperclassWithoutOverride extends Thread implements Shape {
    public double area() {
        return 1.0;
    }

    public void run() {
    }
}
