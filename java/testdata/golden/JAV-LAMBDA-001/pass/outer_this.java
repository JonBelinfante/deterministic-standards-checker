// java-kind: library

package com.example;

public class OuterThis {
    Runnable make() {
        return new Runnable() {
            @Override
            public void run() {
                OuterThis.this.step();
            }
        };
    }

    void step() {
    }
}
