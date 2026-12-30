// java-kind: library

package com.example;

import com.example.io.ObjectInputStream;

public class ImportedOtherPackage {
    public ObjectInputStream open(Object in) throws Exception {
        return new ObjectInputStream(in);
    }
}
