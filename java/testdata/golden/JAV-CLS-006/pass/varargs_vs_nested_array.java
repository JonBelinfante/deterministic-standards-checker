// java-kind: library

package com.example;

interface Source {
    void f(String... a);
}

public class VarargsVsNestedArray implements Source {
    @Override
    public void f(String... a) {
    }

    public void f(String[][] a) {
    }
}
