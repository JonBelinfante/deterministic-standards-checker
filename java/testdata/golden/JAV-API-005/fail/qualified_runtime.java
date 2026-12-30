// java-kind: library

package com.example;

public class QualifiedRuntime {
    public void run() throws Exception {
        java.lang.Runtime.getRuntime().exec("ls");
    }
}
