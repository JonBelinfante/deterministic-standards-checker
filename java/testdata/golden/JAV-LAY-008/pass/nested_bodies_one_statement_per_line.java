// java-kind: library

package com.example;

public class NestedBodiesOneStatementPerLine {
    void run() {
        Runnable task = () -> {
            first();
            second();
        };
        Runnable other = new Runnable() {
            public void run() {
                first();
                second();
            }
        };
    }
}
