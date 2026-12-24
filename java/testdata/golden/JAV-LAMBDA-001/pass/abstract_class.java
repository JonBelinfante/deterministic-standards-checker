// java-kind: library

package com.example;

public class AbstractClass {
    abstract static class Handler {
        abstract void handle(String a);
    }

    Handler make() {
        return new Handler() {
            @Override
            void handle(String a) {
            }
        };
    }
}
