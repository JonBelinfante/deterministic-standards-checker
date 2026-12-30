// java-kind: library

package com.example;

public class UtilRuntime {
    public void run(String c) throws Exception {
        java.util.Runtime.getRuntime().exec(c);
    }
}
