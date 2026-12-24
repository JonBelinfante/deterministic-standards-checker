// java-kind: library

package com.example;

public class QualifiedRuntime {
    public void stop() {
        java.lang.Runtime.getRuntime().halt(1);
    }
}
