// java-kind: library

package com.example;

interface Source {
    void f(int a);
}

public class PrimitiveOverload implements Source {
    @Override
    public void f(int a) {
    }

    public void f(long a) {
    }
}
