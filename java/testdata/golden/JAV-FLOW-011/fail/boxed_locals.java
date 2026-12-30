// java-kind: library

package com.example;

public class BoxedLocals {
    boolean run() {
        Integer a = Integer.valueOf(1000);
        Integer b = Integer.valueOf(1000);
        return a == b;
    }
}
