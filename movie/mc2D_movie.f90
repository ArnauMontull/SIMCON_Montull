!*****************************************************************************
!          Monte Carlo code to simulate at NVT ensemble
!          a 2D system of N atoms inside a square box. Metropolis algorithm.
!          ipot = 1: Lennard-Jones truncated at 2.5 sigma (with tail corrections)
!          ipot = 2: soft disks (LJ + eps, cut at 2^(1/6) sigma)
!          ipot = 3: hard disks of diameter sigma
!*****************************************************************************
program mc2D
  implicit double precision(a-h,o-z)
  double precision nid

  ! 1. Defining dimensions
  dimension r(2,1000)
  parameter (nhis = 500)
  dimension g(nhis)
  common /potential/ eshift, ipot

  INCLUDE 'chdir_to_code.inc'

  ! 2. Reading data and computing related quantities
  open(1, file='mc-lj.data', status='old')
  read(1,*) ncycl, nsamp
  read(1,*) natoms
  read(1,*) tref
  read(1,*) sigma, epsil
  read(1,*) deltax
  read(1,*) ipot
  close(1)

  ! cutoff radius in units of sigma and energy shift of the potential
  eshift = 0.d0
  if (ipot .eq. 1) rc = 2.5d0
  if (ipot .eq. 2) then
     rc = 2.d0**(1.d0/6.d0)
     eshift = 1.d0
  end if
  if (ipot .eq. 3) rc = 1.d0

  ! 3. Reading initial configuration (positions) in A
  open(2, file='mc-conf.data', status='old')
  do is = 1, natoms
     read(2,*) (r(l,is), l=1,2)
  end do
  read(2,*) boxlength
  close(2)

  ! Opening files to write results
  open(3, file='energy-mc.dat', status='unknown')
  open(4, file='pressure-mc.dat', status='unknown')
  open(21, file='movie.dat', status='unknown')

  ! 4. Change to reduced units
  call reduced(natoms, r, boxlength, deltax, sigma)

  temp = tref/epsil
  beta = 1.d0/temp
  pi = 4.d0*datan(1.d0)
  delg = boxlength/(2.d0*dfloat(nhis))
  rho = dfloat(natoms)/boxlength**2
  etail = pi*rho*dfloat(natoms)* &
          (2.d0/(5.d0*rc**10) - 1.d0/rc**4)
  ptail = pi*rho**2* &
          (12.d0/(5.d0*rc**10) - 3.d0/rc**4)
  if (ipot .ne. 1) then
     etail = 0.d0
     ptail = 0.d0
  end if
  do j = 1, nhis
     g(j) = 0.d0
  end do
  macct = 0
  mnonacct = 0
  nsamples = 0
  sumu = 0.d0
  sumu2 = 0.d0
  sump = 0.d0
  sump2 = 0.d0

  do is = 1, natoms
     write(21,*) r(1,is), r(2,is)
  end do

  ! 5. Start the loop to generate new configurations
  do icycl = 1, ncycl
     call mcmove(natoms, r, beta, boxlength, rc, deltax, macct, mnonacct)
     if (mod(icycl,nsamp) .eq. 0) then
        call sample(natoms, r, boxlength, rc, rho, temp, etail, ptail, &
                    upot, press, nhis, g, delg)
        upa = upot/dfloat(natoms)
        write(3,*) icycl, upa
        write(4,*) icycl, press
        do is = 1, natoms
           write(21,*) r(1,is), r(2,is)
        end do
        nsamples = nsamples + 1
        sumu = sumu + upa
        sumu2 = sumu2 + upa*upa
        sump = sump + press
        sump2 = sump2 + press*press
     end if
  end do
  close(3)
  close(4)
  close(21)

  umean = sumu/nsamples
  pmean = sump/nsamples
  usd = dsqrt(dmax1(0.d0, sumu2/nsamples - umean**2))
  psd = dsqrt(dmax1(0.d0, sump2/nsamples - pmean**2))
  acc = dfloat(macct)/dfloat(macct + mnonacct)

  print *, 'T*          = ', temp
  print *, 'rho*        = ', rho
  print *, 'rc*         = ', rc
  print *, 'delta*      = ', deltax
  print *, 'ncycl       = ', ncycl, '  samples = ', nsamples
  print *, 'acceptance  = ', acc
  print *, '<U*>/N      = ', umean, '  sigma_U = ', usd
  print *, '<P*>        = ', pmean, '  sigma_P = ', psd
  print *, 'U*tail/N    = ', etail/dfloat(natoms), '  P*tail = ', ptail

  ! 6. Radial distribution function in reduced units
  open(12, file='gdr-mc.dat', status='unknown')
  do j = 1, nhis
     rr = delg*(dfloat(j) - 0.5d0)
     vb = (dfloat(j)**2 - dfloat(j-1)**2)*delg**2
     nid = pi*vb*rho
     g(j) = g(j)/(dfloat(nsamples)*dfloat(natoms)*nid)
     write(12,*) rr, g(j)
  end do
  close(12)

  ! Hard disks: the virial is a sum of delta functions at contact, so the
  ! pressure comes from the contact value g(sigma+), extrapolated with a
  ! straight line through the bins with 1 < r* < 1.2:
  ! P* = rho* T* (1 + (pi/2) rho* g(sigma+))
  if (ipot .eq. 3) then
     sx = 0.d0
     sy = 0.d0
     sxx = 0.d0
     sxy = 0.d0
     nfit = 0
     do j = 1, nhis
        rr = delg*(dfloat(j) - 0.5d0)
        if (rr .gt. 1.d0 .and. rr .lt. 1.2d0) then
           sx = sx + rr
           sy = sy + g(j)
           sxx = sxx + rr*rr
           sxy = sxy + rr*g(j)
           nfit = nfit + 1
        end if
     end do
     slope = (nfit*sxy - sx*sy)/(nfit*sxx - sx*sx)
     gcont = (sy - slope*sx)/nfit + slope
     phd = rho*temp*(1.d0 + 0.5d0*pi*rho*gcont)
     print *, 'g(sigma+)   = ', gcont
     print *, 'P*(contact) = ', phd, '  Z = P/(rho T) = ', phd/(rho*temp)
  end if

  ! 7. Saving last configuration in A
  open(11, file='newconf.data', status='unknown')
  do is = 1, natoms
     write(11,*) (r(l,is)*sigma, l=1,2)
  end do
  write(11,*) boxlength*sigma
  close(11)

  stop
end program mc2D

!*********************************************************
!              subroutine reduced
!*********************************************************

subroutine reduced(natoms, r, boxlength, deltax, sigma)
  implicit double precision(a-h,o-z)
  dimension r(2,1000)

  boxlength = boxlength/sigma
  deltax = deltax/sigma
  do is = 1, natoms
     do l = 1, 2
        r(l,is) = r(l,is)/sigma
     end do
  end do

  return
end subroutine reduced

!*********************************************************
!              subroutine sample
!*********************************************************

! U* and P* (virial route) of the configuration, with tail corrections.
subroutine sample(natoms, r, boxlength, rc, rho, temp, etail, ptail, &
                  upot, press, nhis, g, delg)
  implicit double precision(a-h,o-z)
  dimension r(2,1000)
  dimension g(nhis)

  upot = 0.d0
  vir = 0.d0

  ! atom-atom interactions
  do is = 1, natoms-1
     do js = is+1, natoms
        call lj(is, js, r, boxlength, rc, pot, virij, nhis, g, delg)
        upot = upot + pot
        vir = vir + virij
     end do
  end do

  upot = upot + etail
  press = rho*temp + vir/(2.d0*boxlength**2) + ptail

  return
end subroutine sample

!*********************************************************
!              subroutine Lennard-Jones
!*********************************************************

subroutine lj(is, js, r, boxlength, rc, pot, virij, nhis, g, delg)
  implicit double precision(a-h,o-z)
  dimension r(2,1000)
  dimension rij(2)
  dimension g(nhis)
  common /potential/ eshift, ipot

  rr2 = 0.d0
  pot = 0.d0
  virij = 0.d0

  do l = 1, 2
     rijl = r(l,js) - r(l,is)
     rij(l) = rijl - boxlength*dnint(rijl/boxlength)
     rr2 = rr2 + rij(l)*rij(l)
  end do

  rr = dsqrt(rr2)

  ! hard disks never overlap in an accepted configuration: pot = virij = 0
  if (rr .lt. rc .and. ipot .ne. 3) then
     ynvrr2 = 1.d0/rr2
     ynvrr6 = ynvrr2*ynvrr2*ynvrr2
     ynvrr12 = ynvrr6*ynvrr6
     forcedist = 24.d0*(2.d0*ynvrr12 - ynvrr6)*ynvrr2
     pot = 4.d0*(ynvrr12 - ynvrr6) + eshift
     virij = forcedist*rr2
  end if

  ! Histogram of pair distances up to L/2 (minimum image).
  if (rr .lt. boxlength/2.d0) then
     ig = int(rr/delg) + 1
     if (ig .ge. 1 .and. ig .le. nhis) g(ig) = g(ig) + 2.d0
  end if

  return
end subroutine lj

!*********************************************************
!              subroutine ener
!*********************************************************

subroutine ener(natoms, io, rio, enerio, r, boxlength, rc)
  implicit double precision(a-h,o-z)
  dimension r(2,1000)
  dimension rio(2)

  enerio = 0.d0
  do js = 1, natoms
     if (js .ne. io) then
        call ljmc(io, js, rio, r, boxlength, rc, pot)
        enerio = enerio + pot
     end if
  end do

  return
end subroutine ener

!*********************************************************
!              subroutine Lennard-Jones (MC)
!*********************************************************

subroutine ljmc(io, js, rio, r, boxlength, rc, pot)
  implicit double precision(a-h,o-z)
  dimension r(2,1000)
  dimension rij(2), rio(2)
  common /potential/ eshift, ipot

  rr2 = 0.d0
  pot = 0.d0
  do l = 1, 2
     rijl = r(l,js) - rio(l)
     rij(l) = rijl - boxlength*dnint(rijl/boxlength)
     rr2 = rr2 + rij(l)*rij(l)
  end do

  rr = dsqrt(rr2)

  if (rr .lt. rc) then
     if (ipot .eq. 3) then
        pot = 1.d0  ! counts one overlap
     else
        ynvrr2 = 1.d0/rr2
        ynvrr6 = ynvrr2*ynvrr2*ynvrr2
        ynvrr12 = ynvrr6*ynvrr6
        pot = 4.d0*(ynvrr12 - ynvrr6) + eshift
     end if
  end if

  return
end subroutine ljmc

!*********************************************************
!              subroutine mcmove
!*********************************************************

subroutine mcmove(natoms, r, beta, boxlength, rc, deltax, macct, mnonacct)
  implicit double precision(a-h,o-z)
  dimension r(2,1000), rold(2), rnew(2)
  common /potential/ eshift, ipot
  logical accept

  ! select a particle at random
  roll = rand()
  io = int(roll*natoms) + 1
  do l = 1, 2
     rold(l) = r(l,io)
  end do

  call ener(natoms, io, rold, enold, r, boxlength, rc)
  do l = 1, 2
     rnew(l) = rold(l) + (rand() - 0.5)*deltax
  end do

  call ener(natoms, io, rnew, ennew, r, boxlength, rc)
  ! hard disks: accept if the new position has no overlap (ennew = number of
  ! overlaps), otherwise Metropolis with exp(-beta*dU)
  if (ipot .eq. 3) then
     accept = ennew .lt. 0.5d0
  else
     accept = rand() .lt. exp(-beta*(ennew - enold))
  end if
  if (accept) then
     do l = 1, 2
        r(l,io) = rnew(l)
     end do
     macct = macct + 1
  else
     mnonacct = mnonacct + 1
  end if

  ! Applying periodic boundary conditions
  do l = 1, 2
     if (r(l,io) .lt. 0) r(l,io) = r(l,io) + boxlength
     if (r(l,io) .gt. boxlength) r(l,io) = r(l,io) - boxlength
  end do

  return
end subroutine mcmove
