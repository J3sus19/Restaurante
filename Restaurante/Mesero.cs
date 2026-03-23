using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace Restaurante
{
    public class Mesero1
    {
        string nombre1 = "Jesus";
        string genero1 = "Masculino";
        string turno1 = "matutino";
        string IMSS1 = "j2v23";
        float sueldo1 = 2300.0f;
        string domicilio1 = "chiapa de corzo";

        public void Mesero_1()
        {
            Console.WriteLine("**Mesero 1**");
            Console.WriteLine("El nombre del mesero es:" + nombre1);
            Console.WriteLine("Su genero es: " + genero1);
            Console.WriteLine("Su turno es: " + turno1);
            Console.WriteLine("Su IMSS es: " +  IMSS1);
            Console.WriteLine("Su sueldo semanal es: " + sueldo1);
            Console.WriteLine("Su domicilio es: " + domicilio1 + "\n");
        }
    }

    public class Mesero2
    {
        string nombre2 = "Alondra";
        string genero2 = "Femenino";
        string turno2 = "vespertino";
        string IMSS2 = "alo23jk";
        float sueldo2 = 1250.5f;
        string domicilio2 = "parque";

        public void Mesero_2()
        {
            Console.WriteLine("**Mesero 2**");
            Console.WriteLine("El nombre del mesero es:" + nombre2);
            Console.WriteLine("Su genero es: " + genero2);
            Console.WriteLine("Su turno es: " + turno2);
            Console.WriteLine("Su IMSS es: " + IMSS2);
            Console.WriteLine("Su sueldo semanal es: " + sueldo2);
            Console.WriteLine("Su domicilio es: " + domicilio2 + "\n");
        }
    }
    public class Mesero3
    {
        string nombre3 = "Ricardo";
        string genero3 = "Masculino?";
        string turno3 = "vespertino";
        string IMSS3 = "ric356u2";
        float sueldo3 = 2050.0f;
        string domicilio3 = "parque";

        public void Mesero_3()
        {
            Console.WriteLine("**Mesero 3**");
            Console.WriteLine("El nombre del mesero es:" + nombre3);
            Console.WriteLine("Su genero es: " + genero3);
            Console.WriteLine("Su turno es: " + turno3);
            Console.WriteLine("Su IMSS es: " + IMSS3);
            Console.WriteLine("Su sueldo semanal es: " + sueldo3);
            Console.WriteLine("Su domicilio es: " + domicilio3 + "\n");
        }
    }
}
