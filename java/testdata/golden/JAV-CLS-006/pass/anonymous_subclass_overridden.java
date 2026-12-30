// java-kind: library

package com.example;

abstract class Base {
    abstract void run();
}

public class AnonymousSubclassOverridden {
    Base make() {
        return new Base() {
            @Override
            void run() {
            }
        };
    }
}
