// java-kind: library

package com.example;

public class NestedTypes {
    static class Inner {
    }

    interface Shape {
    }

    enum Colour {
        RED
    }

    record Point(int x, int y) {
    }

    @interface Marker {
    }

    Runnable make() {
        class Local {
        }
        return new Runnable() {
            public void run() {
            }
        };
    }
}
