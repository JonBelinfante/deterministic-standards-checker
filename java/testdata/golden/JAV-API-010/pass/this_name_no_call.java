// java-kind: library

package com.example;

public class ThisNameNoCall {
    private final String name = "abc";

    public String run() {
        String s = this.name;
        return s;
    }
}
