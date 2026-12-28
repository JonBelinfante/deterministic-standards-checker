// java-kind: library

package com.example;

public class QualifiedCreation {
    public Object run(Outer outer) {
        return outer.new Integer(1);
    }

    private static final class Outer {
    }
}
