// java-kind: library

package com.example;

import java.io.IOException;
import java.io.InputStream;

public class QualifiedNew {
    public Object open(InputStream in) throws IOException {
        return new java.io.ObjectInputStream(in);
    }
}
