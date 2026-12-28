// java-kind: library

package com.example;

interface Shape {
    double area();
}

public class ExternalSuperclassOverridden extends Thread implements Shape {
    @Override
    public double area() {
        return 1.0;
    }

    public void run() {
    }
}
