// java-kind: library

package com.example;

public class QualifiedVariable {
    public void run(String c) throws Exception {
        java.lang.Runtime rt = Runtime.getRuntime();
        rt.exec(c);
    }
}
