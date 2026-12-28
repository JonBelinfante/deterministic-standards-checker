// java-kind: library

package com.example;

import java.io.ObjectInputStream;

public class ArrayCreation {
    public ObjectInputStream[] streams() {
        return new ObjectInputStream[3];
    }
}
