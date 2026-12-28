// java-kind: library

package com.example;

public class NotImported {
    public Object open(Object in) throws Exception {
        return new ObjectInputStream(in);
    }
}
