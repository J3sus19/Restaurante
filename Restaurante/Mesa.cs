using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace Restaurante
{
    public class Mesa15
    {
        Mesero1 mesero1 = new Mesero1();

        int n1_mesa = 15;
        int n1_asientos = 4;
        int n1_personas = 3;

        public void Mesa_15()
        {
            Console.WriteLine("**Clase Mesa**");
            Console.WriteLine("El numero de mesa es:" + n1_mesa);
            Console.WriteLine("Numero de asientos: " + n1_asientos);
            Console.WriteLine("Numero de personas: " + n1_personas + "\n");
            mesero1.Mesero_1();
        }
    }

    public class Mesa18
    {
        Mesero2 mesero2 = new Mesero2();
        int n2_mesa = 18;
        int n2_asientos = 8;
        int n2_personas = 8;

        public void Mesa_18()
        {
            Console.WriteLine("**Mesa 18**");
            Console.WriteLine("El numero de mesa es:" + n2_mesa);
            Console.WriteLine("Numero de asientos: " + n2_asientos);
            Console.WriteLine("Numero de personas: " + n2_personas + "\n");
            mesero2.Mesero_2();
        }
    }
    public class Mesa24
    {
        Mesero3 mesero3 = new Mesero3();
        int n3_mesa = 24;
        int n3_asientos = 2;
        int n3_personas = 2;

        public void Mesa_24()
        {
            Console.WriteLine("**Mesa 24**");
            Console.WriteLine("El numero de mesa es:" + n3_mesa);
            Console.WriteLine("Numero de asientos: " + n3_asientos);
            Console.WriteLine("Numero de personas: " + n3_personas + "\n");
            mesero3.Mesero_3();
        }
    }
}
