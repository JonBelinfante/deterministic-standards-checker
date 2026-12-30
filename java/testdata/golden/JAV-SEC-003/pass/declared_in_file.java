// java-kind: library

package com.example;

public class DeclaredInFile {
    public Object open(Object in) {
        return new ObjectInputStream(in);
    }

    private static final class ObjectInputStream {
        ObjectInputStream(Object in) {
        }
    }
}
