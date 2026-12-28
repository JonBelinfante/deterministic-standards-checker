// java-kind: library

package com.example;

import java.io.IOException;
import java.io.InputStream;

public class QualifiedOtherPackage {
    public Object open(InputStream in) throws IOException {
        return new com.example.io.ObjectInputStream(in);
    }
}
