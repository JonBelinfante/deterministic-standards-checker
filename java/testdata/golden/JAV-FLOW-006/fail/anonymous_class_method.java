// java-kind: library

package com.example;

public class AnonymousClassMethod {
    Runnable create() {
        return new Runnable() {
            @Override
            public void run() {
                step();
                return;
            }
        };
    }

    void step() {
    }
}
