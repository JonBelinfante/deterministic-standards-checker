// java-kind: library

package com.example;

import java.io.IOException;
import java.io.InputStream;
import java.io.ObjectInputFilter;
import java.io.ObjectInputStream;

public class FilterSetAfterwards {
    public ObjectInputStream open(InputStream in, ObjectInputFilter filter) throws IOException {
        ObjectInputStream stream = new ObjectInputStream(in);
        stream.setObjectInputFilter(filter);
        return stream;
    }
}
