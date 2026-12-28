// java-kind: library

package com.example;

import java.io.IOException;
import java.io.InputStream;
import java.io.ObjectInputStream;
import java.util.List;

public class TwoFindings {
    public List<ObjectInputStream> open(InputStream first, InputStream second) throws IOException {
        ObjectInputStream a = new ObjectInputStream(first);
        ObjectInputStream b = new ObjectInputStream(second);
        return List.of(a, b);
    }
}
