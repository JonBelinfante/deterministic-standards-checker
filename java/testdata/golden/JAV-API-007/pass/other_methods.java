// java-kind: library

package com.example;

public class OtherMethods {
    public boolean run() {
        System.out.flush();
        System.err.flush();
        System.out.close();
        return System.err.checkError();
    }
}
