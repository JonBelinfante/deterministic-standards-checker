// java-kind: library

package com.example;

interface Outer {
    void m();

    interface Handler {
    }
}

public class QualifiedNestedInterface {
    Outer.Handler make() {
        return new Outer.Handler() {
            public void m() {
            }
        };
    }
}
