// java-kind: library

package com.example;

public class LangCallName {
    public void run(String c) throws Exception {
        java.lang().Runtime.getRuntime().exec(c);
    }
}
