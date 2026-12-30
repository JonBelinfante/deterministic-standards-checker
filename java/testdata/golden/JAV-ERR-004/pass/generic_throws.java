// java-kind: library

package com.example;

public class GenericThrows {
    public <T extends Exception> void fail(T failure) throws T {
        throw failure;
    }
}
